"""Hybrid + Reranking: dense top-N and BM25 top-N fused with RRF, the fused top-N
re-scored by the cross-encoder, top-k kept. Combines RAG 2 (Hybrid) and RAG 4 (Reranking),
which isolates whether reranking adds value on top of hybrid candidate generation."""
from __future__ import annotations

import time

from .base import Pipeline, Retrieval, _ms
from .hybrid import rrf


class HybridRerankRAG(Pipeline):
    name = "hybrid_rerank"

    def retrieve(self, question: str) -> Retrieval:
        rc = self.cfg["retrieval"]
        t0 = time.perf_counter()
        dense = self.res.dense(question, rc["dense_candidates"])
        sparse = self.res.bm25.search(question, rc["bm25_candidates"])
        fused = rrf([[d for d, _ in dense], [d for d, _ in sparse]], rc["rrf_c"])[: rc["dense_candidates"]]
        t_ret = _ms(t0)
        t1 = time.perf_counter()
        ids = [d for d, _ in fused]
        scores = self.res.reranker.score(question, [self.res.text(d) for d in ids])
        ranked = sorted(zip(ids, scores), key=lambda x: (-float(x[1]), x[0]))
        return Retrieval(self._chunks(ranked), {"retrieval": t_ret, "rerank": _ms(t1)},
                         extra={"dense_top": [d for d, _ in dense[: self.k]],
                                "bm25_top": [d for d, _ in sparse[: self.k]],
                                "fused_top": ids[: self.k]})
