"""No-retrieval baseline: the same GPT-OSS 120B, prompt and settings, with no documents."""
from __future__ import annotations

from .base import Pipeline, Retrieval


class NoRetrievalBaseline(Pipeline):
    name = "baseline"

    def retrieve(self, question: str) -> Retrieval:
        return Retrieval([], {})
