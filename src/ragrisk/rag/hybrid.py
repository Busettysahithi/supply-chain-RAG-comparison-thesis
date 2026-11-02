"""Hybrid RAG: dense top-N and BM25 top-N fused with Reciprocal Rank Fusion (proposal §7.9.2)."""
from __future__ import annotations

import time

from .base import Pipeline, Retrieval, _ms


def rrf(rankings: list[list[str]], c: int) -> list[tuple[str, float]]:
    """RRF score(d) = sum over rankings of 1 / (c + rank_d), rank starting at 1.
    Ties are broken by doc_id so the fused order is deterministic."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, d in enumerate(ranking, start=1):
            scores[d] = scores.get(d, 0.0) + 1.0 / (c + rank)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))


class HybridRAG(Pipeline):
    name = "hybrid"

    def retrieve(self, question: str) -> Retrieval:
        rc = self.cfg["retrieval"]
        t0 = time.perf_counter()
        dense = self.res.dense(question, rc["dense_candidates"])
        sparse = self.res.bm25.search(question, rc["bm25_candidates"])
        fused = rrf([[d for d, _ in dense], [d for d, _ in sparse]], rc["rrf_c"])
        return Retrieval(self._chunks(fused), {"retrieval": _ms(t0)},
                         extra={"dense_top": [d for d, _ in dense[:self.k]],
                                "bm25_top": [d for d, _ in sparse[:self.k]]})
