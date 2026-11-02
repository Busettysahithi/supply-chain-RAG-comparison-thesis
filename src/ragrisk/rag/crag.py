"""Corrective RAG (CRAG; Yan et al., 2024), adapted to a closed knowledge base.

1. Dense retrieval of N candidates.
2. Retrieval evaluator: GPT-OSS grades every candidate relevant / partial / irrelevant
   (one batched call, call_role="retrieval_grade").
3. Corrective action
     correct    >= 1 relevant doc       -> keep relevant docs (then partial) up to k
     otherwise  corrective retrieval:   GPT-OSS rewrites the query (call_role="query_rewrite"),
                hybrid dense+BM25 search over the KB for NEW candidates, which are graded again
     corrected  relevant docs found in the second round
     ambiguous  only partial docs found -> pass the partial docs
     incorrect  nothing usable          -> pass NO documents, so the generator refuses
The original paper falls back to web search; the thesis scope is a closed DataCo knowledge base,
so the corrective step searches the KB again with a rewritten query instead. The paper's
"decompose-then-recompose" strip filtering is not applied: KB documents are already short
(<= 220 words) and self-contained.
"""
from __future__ import annotations

import json
import re
import time
from typing import Any

from .base import Pipeline, Retrieval, _ms
from .hybrid import rrf
from .prompt import _read, parse_rewrites, rewrite_messages

GRADES = ("relevant", "partial", "irrelevant")


def grade_messages(question: str, docs: list[tuple[str, str]]) -> list[dict[str, str]]:
    body = "\n\n".join(text for _, text in docs)
    return [{"role": "system", "content": _read("crag_grade.txt")},
            {"role": "user", "content": f"Question: {question}\n\nDocuments:\n\n{body}"}]


def parse_grades(text: str, doc_ids: list[str]) -> tuple[dict[str, str], bool]:
    """Returns ({doc_id: grade}, ok). On unparseable output every doc is graded 'partial'
    (fail-open: a parsing failure must not masquerade as a correct refusal)."""
    m = re.search(r"\{.*\}", text, re.S)
    try:
        data = json.loads(m.group(0)) if m else None
        grades = {str(g["doc_id"]).strip("[]"): str(g["grade"]).lower().strip() for g in data["grades"]}
    except Exception:  # noqa: BLE001
        return {d: "partial" for d in doc_ids}, False
    out = {d: grades.get(d, "irrelevant") for d in doc_ids}
    out = {d: (g if g in GRADES else "irrelevant") for d, g in out.items()}
    return out, True


class CorrectiveRAG(Pipeline):
    name = "crag"

    def _grade(self, question: str, ids: list[str], llm_calls: list[dict]) -> tuple[dict[str, str], bool, float]:
        t0 = time.perf_counter()
        call = self.gen.chat(grade_messages(question, [(d, self.res.text(d)) for d in ids]),
                             call_role="retrieval_grade", max_tokens=self.cfg["crag"]["grade_max_tokens"])
        llm_calls.append(_log(call))
        grades, ok = parse_grades(call["text"], ids)
        return grades, ok, call["latency_ms"] if not call.get("cached") else _ms(t0)

    def retrieve(self, question: str) -> Retrieval:
        cc = self.cfg["crag"]
        llm_calls: list[dict[str, Any]] = []
        timing = {"retrieval": 0.0, "grading": 0.0, "expansion": 0.0}

        t0 = time.perf_counter()
        first = self.res.dense(question, cc["candidates"])
        timing["retrieval"] += _ms(t0)
        scores = dict(first)
        grades, ok1, t_g = self._grade(question, [d for d, _ in first], llm_calls)
        timing["grading"] += t_g
        rounds = [{"round": 1, "query": question, "grades": grades, "parse_ok": ok1}]

        relevant = [d for d, _ in first if grades[d] == "relevant"]
        partial = [d for d, _ in first if grades[d] == "partial"]
        action = "correct"
        if not relevant:
            call = self.gen.chat(rewrite_messages(question, 1), call_role="query_rewrite",
                                 max_tokens=self.cfg["generator"]["rewrite_max_tokens"])
            llm_calls.append(_log(call))
            timing["expansion"] += call["latency_ms"]
            rewritten = (parse_rewrites(call["text"], 1, question) or [question])[0]
            t1 = time.perf_counter()
            seen = set(scores)
            dense2 = self.res.dense(rewritten, self.cfg["retrieval"]["dense_candidates"])
            sparse2 = self.res.bm25.search(f"{question} {rewritten}", self.cfg["retrieval"]["bm25_candidates"])
            fused = [(d, s) for d, s in rrf([[d for d, _ in dense2], [d for d, _ in sparse2]],
                                            self.cfg["retrieval"]["rrf_c"]) if d not in seen][: cc["candidates"]]
            timing["retrieval"] += _ms(t1)
            scores.update(dict(fused))
            if fused:
                grades2, ok2, t_g2 = self._grade(question, [d for d, _ in fused], llm_calls)
                timing["grading"] += t_g2
                rounds.append({"round": 2, "query": rewritten, "grades": grades2, "parse_ok": ok2})
                relevant = [d for d, _ in fused if grades2[d] == "relevant"]
                partial += [d for d, _ in fused if grades2[d] == "partial"]
            action = "corrected" if relevant else ("ambiguous" if partial else "incorrect")

        keep = (relevant + [d for d in partial if d not in relevant])[: self.k]
        ranked = [(d, scores[d]) for d in keep]
        return Retrieval(self._chunks(ranked), timing, llm_calls=llm_calls,
                         extra={"crag_action": action, "crag_rounds": rounds,
                                "crag_grading_parse_ok": all(r["parse_ok"] for r in rounds),
                                "n_relevant": len(relevant), "n_partial": len(partial)})


def _log(call: dict[str, Any]) -> dict[str, Any]:
    return {k: call.get(k) for k in ("call_role", "usage", "latency_ms", "cached", "finish_reason",
                                     "system_fingerprint", "model")} | {"text": call.get("text")}
