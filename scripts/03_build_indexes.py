"""Stage 4: embed the 100-doc KB with every candidate embedding model and build one
Chroma collection per model (the pilot then picks one). BM25 is rebuilt
deterministically from documents.jsonl at load time, so it needs no artefact.

Output: data/vectorstore/ (Chroma) + data/vectorstore/MANIFEST.json
"""
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402

from ragrisk.config import load_config  # noqa: E402
from ragrisk.index.bm25_index import BM25Index  # noqa: E402
from ragrisk.index.embed import Embedder  # noqa: E402
from ragrisk.index.vector_store import VectorStore, build_collection  # noqa: E402
from ragrisk.io_utils import read_json, read_jsonl, sha256, write_json  # noqa: E402


def main():
    cfg = load_config()
    kb_dir, vs_dir = cfg["paths"]["kb_dir"], cfg["paths"]["vectorstore_dir"]
    kb_manifest = read_json(kb_dir / "MANIFEST.json")
    kb_hash = sha256(kb_dir / "documents.jsonl")
    if kb_hash != kb_manifest["documents.jsonl"]["sha256"]:
        raise SystemExit("documents.jsonl hash mismatch; rerun 02_build_kb.py")
    docs = read_jsonl(kb_dir / "documents.jsonl")
    texts = [d["text"] for d in docs]

    models = {}
    for key in cfg["embedding"]["candidates"]:
        t0 = time.perf_counter()
        emb = Embedder(key)
        vecs = emb.embed_passages(texts)
        lengths = emb.token_lengths(texts)
        truncated = [d["doc_id"] for d, n in zip(docs, lengths) if n > emb.max_seq_length]
        build_collection(vs_dir, key, docs, vecs)

        # Sanity: each document must retrieve itself first (exact-duplicate query).
        store = VectorStore(vs_dir, key)
        self_hits = sum(store.search(v, 1)[0][0] == d["doc_id"] for d, v in zip(docs, vecs))
        models[key] = {
            "hf_model": emb.spec["hf"], "dim": int(vecs.shape[1]), "max_seq_length": emb.max_seq_length,
            "max_doc_tokens": int(max(lengths)), "truncated_docs": len(truncated),
            "truncated_doc_ids": truncated, "self_retrieval_at_1": f"{self_hits}/{len(docs)}",
            "build_seconds": round(time.perf_counter() - t0, 1),
        }
        print(f"{key}: dim={vecs.shape[1]} max_tokens={max(lengths)}/{emb.max_seq_length} "
              f"truncated={len(truncated)} self@1={self_hits}/{len(docs)}")
        assert np.allclose(np.linalg.norm(vecs, axis=1), 1.0, atol=1e-3)

    bm25 = BM25Index(docs)
    bm25_self = sum(bm25.search(d["text"], 1)[0][0] == d["doc_id"] for d in docs)
    print(f"bm25: self@1={bm25_self}/{len(docs)}")

    write_json({
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "kb_sha256": kb_hash, "n_docs": len(docs), "embedding_models": models,
        "bm25": {"tokenizer": "lowercase \\w+ minus small stop-word list", "k1": 1.5, "b": 0.75,
                 "self_retrieval_at_1": f"{bm25_self}/{len(docs)}"},
    }, vs_dir / "MANIFEST.json")


if __name__ == "__main__":
    main()
