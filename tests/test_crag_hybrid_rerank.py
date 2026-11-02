"""CRAG decision logic and Hybrid+Reranking on the real KB/indexes with a scripted generator."""
import json
import re

import pytest

from ragrisk.config import load_config
from ragrisk.constants import REFUSAL
from ragrisk.eval.run_pipelines import MockGenerator
from ragrisk.rag.crag import CorrectiveRAG, parse_grades
from ragrisk.rag.hybrid_rerank import HybridRerankRAG
from ragrisk.rag.resources import Resources

CFG = load_config()
pytestmark = pytest.mark.skipif(not (CFG["paths"]["vectorstore_dir"] / "MANIFEST.json").exists(),
                                reason="run scripts/03_build_indexes.py first")


class ScriptedGrader(MockGenerator):
    """Grades documents by a rule; everything else behaves like the mock generator."""

    def __init__(self, rule):
        self.rule = rule
        self.calls = []

    def chat(self, messages, *, call_role, max_tokens=None):
        self.calls.append(call_role)
        if call_role != "retrieval_grade":
            return super().chat(messages, call_role=call_role, max_tokens=max_tokens)
        ids = re.findall(r"^\[([A-Z]+-[^\]]+)\]", messages[-1]["content"], re.M)
        out = super().chat([{"role": "user", "content": "x"}], call_role="warmup")
        out["text"] = json.dumps({"grades": [{"doc_id": d, "grade": self.rule(d)} for d in ids]})
        out["call_role"] = call_role
        return out


@pytest.fixture(scope="module")
def res():
    return Resources(CFG)


def test_parse_grades_handles_noise_missing_and_garbage():
    g, ok = parse_grades('thinking... {"grades":[{"doc_id":"[A-1]","grade":"Relevant"},'
                         '{"doc_id":"B-2","grade":"weird"}]} trailing', ["A-1", "B-2", "C-3"])
    assert ok and g == {"A-1": "relevant", "B-2": "irrelevant", "C-3": "irrelevant"}
    g, ok = parse_grades("not json at all", ["A-1"])
    assert not ok and g == {"A-1": "partial"}          # fail-open


def test_crag_correct_keeps_only_relevant(res):
    gen = ScriptedGrader(lambda d: "relevant" if d == "SHIP-first-class" else "irrelevant")
    r = CorrectiveRAG(res, gen, CFG).retrieve("What is the late-delivery rate for First Class shipping?")
    assert r.extra["crag_action"] == "correct"
    assert [c.doc_id for c in r.chunks] == ["SHIP-first-class"]
    assert gen.calls == ["retrieval_grade"]           # no corrective round needed


def test_crag_incorrect_passes_no_documents_and_refuses(res):
    gen = ScriptedGrader(lambda d: "irrelevant")
    p = CorrectiveRAG(res, gen, CFG)
    r = p.retrieve("What was the weather on delivery days?")
    assert r.extra["crag_action"] == "incorrect" and r.chunks == []
    assert gen.calls == ["retrieval_grade", "query_rewrite", "retrieval_grade"]
    row = p.answer("What was the weather on delivery days?")
    assert row["answer"] == REFUSAL and row["refused"]
    # grading and rewrite tokens are accounted separately from answer tokens
    assert row["tokens"]["grade_prompt"] is not None and row["tokens"]["rewrite_prompt"] is not None
    roles = [c["call_role"] for c in row["llm_calls"]]
    assert roles == ["retrieval_grade", "query_rewrite", "retrieval_grade", "answer_generation"]
    assert row["timing_ms"]["grading"] >= 0


def test_crag_corrected_uses_second_round(res):
    first = {d for d, _ in res.dense("Which products were in order 3444?", CFG["crag"]["candidates"])}
    gen = ScriptedGrader(lambda d: "irrelevant" if d in first else "relevant")
    r = CorrectiveRAG(res, gen, CFG).retrieve("Which products were in order 3444?")
    assert r.extra["crag_action"] == "corrected"
    assert r.chunks and not ({c.doc_id for c in r.chunks} & first)
    assert len(r.extra["crag_rounds"]) == 2


def test_hybrid_rerank_returns_k_unique_reranked(res):
    r = HybridRerankRAG(res, MockGenerator(), CFG).retrieve("What is the late-delivery rate for First Class shipping?")
    ids = [c.doc_id for c in r.chunks]
    assert len(ids) == CFG["retrieval"]["k"] == len(set(ids))
    assert "SHIP-first-class" in ids
    scores = [c.score for c in r.chunks]
    assert scores == sorted(scores, reverse=True)
    assert r.timing_ms["rerank"] > 0
