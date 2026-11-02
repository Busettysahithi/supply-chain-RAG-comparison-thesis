"""Stage 3: build the 100-document knowledge base (50 order + 50 summary) and verify it.

Refuses to run if the golden sources no longer match their manifest hashes.
Outputs: data/kb/documents.jsonl (read-only), data/kb/MANIFEST.json,
data/kb/documents_preview.md (human-readable copy for review).
"""
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ragrisk.config import load_config  # noqa: E402
from ragrisk.io_utils import read_golden, read_json, sha256, write_json, write_jsonl  # noqa: E402
from ragrisk.kb import fmt  # noqa: E402
from ragrisk.kb.summaries import build_summary_docs  # noqa: E402
from ragrisk.kb.textualize import build_order_docs  # noqa: E402
from ragrisk.kb.verify import verify_kb  # noqa: E402


def main() -> None:
    cfg = load_config()
    src_dir, kb_dir = cfg["paths"]["golden_source_dir"], cfg["paths"]["kb_dir"]
    manifest = read_json(src_dir / "MANIFEST.json")
    for name, meta in manifest["files"].items():
        if sha256(src_dir / name) != meta["sha256"]:
            sys.exit(f"{name} hash does not match MANIFEST.json; rerun 01_prepare_data.py")

    full = read_golden(src_dir / "golden_source_full.csv")
    orders = read_golden(src_dir / "golden_source_orders.csv")

    docs = build_order_docs(orders) + build_summary_docs(full, cfg["kb"])
    report = verify_kb(docs, full, orders, cfg["kb"], cfg["sample"]["n_orders"])
    print(f"verification: {report['numbers_checked']} numbers checked, {len(report['errors'])} errors")
    if not report["ok"]:
        for e in report["errors"][:50]:
            print("  -", e)
        sys.exit(1)

    kb_hash = write_jsonl(docs, kb_dir / "documents.jsonl")

    words = {t: [fmt.word_count(d["text"]) for d in docs if d["doc_type"] == t]
             for t in sorted({d["doc_type"] for d in docs})}
    write_json({
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "documents.jsonl": {"sha256": kb_hash, "n_docs": len(docs)},
        "source_hashes": {k: v["sha256"] for k, v in manifest["files"].items()},
        "doc_type_counts": dict(Counter(d["doc_type"] for d in docs)),
        "word_count_by_type": {t: {"min": min(w), "max": max(w), "mean": round(sum(w) / len(w), 1)}
                               for t, w in words.items()},
        "verification": {"numbers_checked": report["numbers_checked"], "errors": 0},
    }, kb_dir / "MANIFEST.json")

    with open(kb_dir / "documents_preview.md", "w", encoding="utf-8") as f:
        f.write("# Knowledge base preview (generated; do not edit)\n\n")
        for d in docs:
            f.write(f"## {d['doc_id']} ({d['doc_type']}, {fmt.word_count(d['text'])} words)\n\n{d['text']}\n\n")

    print(f"wrote {len(docs)} docs: {dict(Counter(d['doc_type'] for d in docs))}")


if __name__ == "__main__":
    main()
