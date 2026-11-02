"""Sentence-transformer embedders with the model-specific query/passage prefixes."""
from __future__ import annotations

from functools import lru_cache

import numpy as np

EMBEDDING_MODELS = {
    "all-MiniLM-L6-v2": {"hf": "sentence-transformers/all-MiniLM-L6-v2", "query": "", "passage": ""},
    "bge-small-en-v1.5": {"hf": "BAAI/bge-small-en-v1.5",
                          "query": "Represent this sentence for searching relevant passages: ", "passage": ""},
    "e5-base-v2": {"hf": "intfloat/e5-base-v2", "query": "query: ", "passage": "passage: "},
}


class Embedder:
    def __init__(self, key: str):
        from sentence_transformers import SentenceTransformer

        if key not in EMBEDDING_MODELS:
            raise ValueError(f"unknown embedding model {key}; choose from {list(EMBEDDING_MODELS)}")
        self.key = key
        self.spec = EMBEDDING_MODELS[key]
        self.model = SentenceTransformer(self.spec["hf"], device="cpu")
        self.max_seq_length = self.model.max_seq_length

    def embed_passages(self, texts: list[str]) -> np.ndarray:
        return self.model.encode([self.spec["passage"] + t for t in texts], normalize_embeddings=True,
                                 batch_size=32, show_progress_bar=False)

    def embed_queries(self, texts: list[str]) -> np.ndarray:
        return self.model.encode([self.spec["query"] + t for t in texts], normalize_embeddings=True,
                                 batch_size=32, show_progress_bar=False)

    def token_lengths(self, texts: list[str]) -> list[int]:
        tok = self.model.tokenizer
        return [len(tok(self.spec["passage"] + t, add_special_tokens=True)["input_ids"]) for t in texts]


@lru_cache(maxsize=4)
def get_embedder(key: str) -> Embedder:
    return Embedder(key)
