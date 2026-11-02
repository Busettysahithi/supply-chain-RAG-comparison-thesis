"""BM25 sparse index over the same document texts as the vector store."""
from __future__ import annotations

import re
from typing import Any

import numpy as np
from rank_bm25 import BM25Okapi

# Small English stop-word list: question words would otherwise dominate short queries.
STOPWORDS = frozenset("""
a an and are as at be by did do does for from had has have how in is it its of on or that the
their there these this to was were what when where which who why will with
""".split())

TOKEN_RE = re.compile(r"\w+", re.UNICODE)


def tokenize(text: str) -> list[str]:
    return [t for t in TOKEN_RE.findall(text.lower()) if t not in STOPWORDS]


class BM25Index:
    def __init__(self, docs: list[dict[str, Any]], k1: float = 1.5, b: float = 0.75):
        self.ids = [d["doc_id"] for d in docs]
        self.bm25 = BM25Okapi([tokenize(d["text"]) for d in docs], k1=k1, b=b)

    def search(self, query: str, n: int) -> list[tuple[str, float]]:
        """Top-n (doc_id, BM25 score), highest first; ties broken by doc_id."""
        scores = self.bm25.get_scores(tokenize(query))
        order = sorted(range(len(self.ids)), key=lambda i: (-scores[i], self.ids[i]))[:n]
        return [(self.ids[i], float(scores[i])) for i in order]


class Reranker:
    def __init__(self, model_name: str):
        from sentence_transformers import CrossEncoder

        self.model_name = model_name
        self.model = CrossEncoder(model_name, device="cpu")

    def score(self, query: str, texts: list[str]) -> np.ndarray:
        return np.asarray(self.model.predict([(query, t) for t in texts], show_progress_bar=False), dtype=float)
