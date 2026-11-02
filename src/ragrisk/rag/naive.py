"""Naïve RAG: dense cosine top-k (proposal §7.9.1)."""
from __future__ import annotations

import time

from .base import Pipeline, Retrieval, _ms


class NaiveRAG(Pipeline):
    name = "naive"

    def retrieve(self, question: str) -> Retrieval:
        t0 = time.perf_counter()
        ranked = self.res.dense(question, self.k)
        return Retrieval(self._chunks(ranked), {"retrieval": _ms(t0)})
