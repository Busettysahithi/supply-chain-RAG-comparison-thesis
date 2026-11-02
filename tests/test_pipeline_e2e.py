"""End-to-end test over the real KB and indexes with an offline mock generator
(no API calls): retrieval for all four RAGs, the runner, scoring and statistics."""
import json

import pandas as pd
import pytest

from ragrisk.config import load_config
from ragrisk.constants import REFUSAL
from ragrisk.eval.evaluate import custom_scores
from ragrisk.eval.run_pipelines import MockGenerator, run
from ragrisk.io_utils import read_jsonl
from ragrisk.rag.factory import build_pipelines
from ragrisk.rag.resources import Resources
from ragrisk.stats import tests as T

CFG = load_config()
VS = CFG["paths"]["vectorstore_dir"] / "MANIFEST.json"
pytestmark = pytest.mark.skipif(not VS.exists(), reason="run scripts/03_build_indexes.py first")


@pytest.fixture(scope="module")
def setup():
    docs = {d["doc_id"]: d for d in read_jsonl(CFG["paths"]["kb_dir"] / "documents.jsonl")}
    order = next(d for d in docs if d.startswith("ORD-"))
    oid = order.split("-")[1]
    golden = [
        {"qid": "T1", "type": "geographic", "question": "What is the late-delivery rate for First Class shipping?",
         "reference_answer": "First Class has a late-delivery rate of 95.3%.", "reference_numbers": [95.3],
         "evidence_doc_ids": ["SHIP-first-class"], "answerable": True},
        {"qid": "T2", "type": "direct_factual", "question": f"What was the delivery status of order {oid}?",
         "reference_answer": f"Order {oid} delivery status.", "reference_numbers": [],
         "evidence_doc_ids": [order], "answerable": True},
        {"qid": "T3", "type": "category_level", "question": "How profitable was the Cleats product category?",
         "reference_answer": "Cleats profit.", "reference_numbers": [], "evidence_doc_ids": ["CAT-cleats"],
         "answerable": True},
        {"qid": "T4", "type": "unanswerable", "question": "What was the weather on delivery days in 2019?",
         "reference_answer": REFUSAL, "reference_numbers": [], "evidence_doc_ids": [], "answerable": False},
    ]
    return docs, golden


def test_each_rag_returns_k_chunks_and_finds_obvious_evidence(setup):
    docs, golden = setup
    pipes = build_pipelines(CFG, MockGenerator(), Resources(CFG))
    for name, p in pipes.items():
        for q in golden:
            r = p.retrieve(q["question"])
            if name == "baseline":
                assert r.chunks == []
                continue
            ids = [c.doc_id for c in r.chunks]
            k = CFG["retrieval"]["k"]
            # CRAG passes only documents its evaluator approved (<= k, possibly none); all others pass exactly k.
            assert (len(ids) <= k if name == "crag" else len(ids) == k) and len(set(ids)) == len(ids)
            assert [c.rank for c in r.chunks] == list(range(1, len(ids) + 1))
            if q["answerable"] and q["qid"] != "T3":
                assert q["evidence_doc_ids"][0] in ids, f"{name} missed {q['evidence_doc_ids']} for {q['qid']}"
    mq = pipes["multiquery"].retrieve(golden[0]["question"])
    assert mq.extra["n_rewrites"] == 3 and mq.llm_calls[0]["call_role"] == "query_rewrite"


def test_runner_scoring_and_stats(setup, tmp_path):
    docs, golden = setup
    gpath = tmp_path / "golden.jsonl"
    gpath.write_text("\n".join(json.dumps(g) for g in golden), encoding="utf-8")
    meta = {"run_id": "test", "config_hash": "x"}
    out = run(CFG, gpath, tmp_path / "run", MockGenerator(), meta)
    rows = read_jsonl(out)
    conditions = CFG["metrics"]["conditions"]
    assert len(rows) == len(golden) * len(conditions)
    assert {r["pipeline"] for r in rows} == set(conditions)
    for r in rows:
        assert set(r["timing_ms"]) >= {"retrieval", "expansion", "rerank", "grading", "generation", "total"}
        roles = [c["call_role"] for c in r["llm_calls"]]
        assert roles[-1] == "answer_generation"
        assert ("retrieval_grade" in roles) == (r["pipeline"] == "crag")
        if r["pipeline"] == "multiquery":
            assert "query_rewrite" in roles
        if r["pipeline"] not in ("multiquery", "crag"):
            assert roles == ["answer_generation"]
    assert all(r["refused"] for r in rows if r["pipeline"] == "baseline")

    # Resume: a second call adds nothing.
    run(CFG, gpath, tmp_path / "run", MockGenerator(), meta)
    assert len(read_jsonl(out)) == len(rows)

    scores = custom_scores(rows, {g["qid"]: g for g in golden}, docs, CFG, [])
    assert len(scores) == len(rows)
    assert scores.loc[~scores["answerable"], "correct_refusal"].notna().all()
    w = scores[scores["answerable"]].pivot_table(index="qid", columns="pipeline", values="answer_correctness")
    f = T.friedman(w[CFG["metrics"]["rag_conditions"]])
    assert 0.0 <= f["p"] <= 1.0
    assert isinstance(T.describe(w), pd.DataFrame)
