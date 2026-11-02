"""ChromaDB persistent vector store (cosine space), one collection per embedding model."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import chromadb
import numpy as np


def collection_name(embedding_key: str) -> str:
    return "kb__" + embedding_key.replace(".", "_")


def build_collection(persist_dir: Path, embedding_key: str, docs: list[dict[str, Any]],
                     embeddings: np.ndarray) -> None:
    client = chromadb.PersistentClient(path=str(persist_dir))
    name = collection_name(embedding_key)
    if name in [c.name for c in client.list_collections()]:
        client.delete_collection(name)
    # High ef values make HNSW effectively exact for a 100-document corpus.
    col = client.create_collection(name, metadata={"hnsw:space": "cosine", "hnsw:construction_ef": 200,
                                                   "hnsw:search_ef": 200, "hnsw:M": 32})
    col.add(ids=[d["doc_id"] for d in docs], documents=[d["text"] for d in docs],
            metadatas=[d["metadata"] for d in docs], embeddings=embeddings.tolist())


class VectorStore:
    def __init__(self, persist_dir: Path, embedding_key: str):
        self.client = chromadb.PersistentClient(path=str(persist_dir))
        self.col = self.client.get_collection(collection_name(embedding_key))

    def count(self) -> int:
        return self.col.count()

    def search(self, query_embedding: np.ndarray, n: int) -> list[tuple[str, float]]:
        """Top-n (doc_id, cosine similarity), highest first; ties broken by doc_id."""
        res = self.col.query(query_embeddings=[query_embedding.tolist()], n_results=n,
                             include=["distances"])
        hits = [(i, 1.0 - d) for i, d in zip(res["ids"][0], res["distances"][0])]
        return sorted(hits, key=lambda x: (-round(x[1], 9), x[0]))
