"""Reranking-Based RAG: dense top-N, then a cross-encoder rescores (query, chunk) pairs
and the top-k by rerank score are kept (proposal §7.9.4)."""
from __future__ import annotations

import time

from .base import Pipeline, Retrieval, _ms


class RerankRAG(Pipeline):
    name = "rerank"

    def retrieve(self, question: str) -> Retrieval:
        n = self.cfg["retrieval"]["dense_candidates"]
        t0 = time.perf_counter()
        first = self.res.dense(question, n)
        t_ret = _ms(t0)
        t1 = time.perf_counter()
        scores = self.res.reranker.score(question, [self.res.text(d) for d, _ in first])
        ranked = sorted(zip([d for d, _ in first], scores), key=lambda x: (-float(x[1]), x[0]))
        return Retrieval(self._chunks(ranked), {"retrieval": t_ret, "rerank": _ms(t1)},
                         extra={"first_stage_top": [d for d, _ in first[:self.k]]})
