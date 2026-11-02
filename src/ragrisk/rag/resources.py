"""Shared retrieval resources (KB, embedder, Chroma, BM25, reranker), loaded once per run."""
from __future__ import annotations

from functools import cached_property
from typing import Any

from ragrisk.index.bm25_index import BM25Index, Reranker
from ragrisk.index.embed import get_embedder
from ragrisk.index.vector_store import VectorStore
from ragrisk.io_utils import read_jsonl


class Resources:
    def __init__(self, cfg: dict[str, Any], embedding_key: str | None = None, reranker_model: str | None = None):
        self.cfg = cfg
        self.docs = {d["doc_id"]: d for d in read_jsonl(cfg["paths"]["kb_dir"] / "documents.jsonl")}
        self.embedding_key = embedding_key or cfg["embedding"]["model"]
        self.reranker_model = reranker_model or cfg["reranker"]["model"]

    def text(self, doc_id: str) -> str:
        return self.docs[doc_id]["text"]

    @cached_property
    def embedder(self):
        return get_embedder(self.embedding_key)

    @cached_property
    def store(self) -> VectorStore:
        store = VectorStore(self.cfg["paths"]["vectorstore_dir"], self.embedding_key)
        if store.count() != len(self.docs):
            raise RuntimeError(f"vector store has {store.count()} docs, KB has {len(self.docs)}; rebuild indexes")
        return store

    @cached_property
    def bm25(self) -> BM25Index:
        return BM25Index(list(self.docs.values()))

    @cached_property
    def reranker(self) -> Reranker:
        return Reranker(self.reranker_model)

    def dense(self, query: str, n: int) -> list[tuple[str, float]]:
        return self.store.search(self.embedder.embed_queries([query])[0], n)
