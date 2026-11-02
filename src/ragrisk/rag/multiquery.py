"""Multi-Query RAG: GPT-OSS rewrites the question n ways, each query retrieves dense top-k,
results are deduplicated and ranked by maximum cosine score (proposal §7.9.3).

The rewrite call is a separate LLM call with call_role="query_rewrite", logged
apart from answer generation (own tokens, latency and cost).
"""
from __future__ import annotations

import time

from .base import Pipeline, Retrieval, _ms
from .prompt import parse_rewrites, rewrite_messages


def merge_max(results: list[list[tuple[str, float]]]) -> list[tuple[str, float]]:
    best: dict[str, float] = {}
    for hits in results:
        for d, s in hits:
            best[d] = max(best.get(d, float("-inf")), s)
    return sorted(best.items(), key=lambda x: (-round(x[1], 9), x[0]))


class MultiQueryRAG(Pipeline):
    name = "multiquery"

    def retrieve(self, question: str) -> Retrieval:
        n = self.cfg["retrieval"]["multiquery_n"]
        call = self.gen.chat(rewrite_messages(question, n), call_role="query_rewrite",
                             max_tokens=self.cfg["generator"]["rewrite_max_tokens"])
        rewrites = parse_rewrites(call["text"], n, question)
        t0 = time.perf_counter()
        queries = [question] + rewrites
        merged = merge_max([self.res.dense(q, self.k) for q in queries])
        log = {k: call.get(k) for k in ("call_role", "usage", "latency_ms", "cached", "finish_reason",
                                        "system_fingerprint", "model")}
        return Retrieval(self._chunks(merged), {"expansion": call["latency_ms"], "retrieval": _ms(t0)},
                         llm_calls=[log], extra={"rewrites": rewrites, "n_rewrites": len(rewrites)})
