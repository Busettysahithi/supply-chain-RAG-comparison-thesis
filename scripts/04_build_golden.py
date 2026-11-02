"""Stage 5: build the golden evaluation set (120 Qs) and a disjoint pilot/dev set (20 Qs).

Fact sheets: pandas (golden sources) -> wording: Gemini -> validation: code.
Outputs (read-only, hashed in data/golden/MANIFEST.json):
  golden_eval.jsonl, golden_dev.jsonl, authoring_log.jsonl, validation_report.json
"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ragrisk.config import load_config  # noqa: E402
from ragrisk.golden import facts as F  # noqa: E402
from ragrisk.golden.generate import author_all, sheet_dict, to_record  # noqa: E402
from ragrisk.io_utils import read_golden, read_json, read_jsonl, sha256, write_json, write_jsonl  # noqa: E402
from ragrisk.llm.gemini import GeminiClient  # noqa: E402

# (eval, dev) counts per type; eval totals 96 answerable + 24 unanswerable = 120
PLAN = {
    "direct_factual": (13, 2),
    "comparative": (13, 2),
    "category_level": (11, 2),
    "geographic": (11, 2),
    "profit_related": (11, 2),
    "risk_explanation": (13, 2),
    "multi_condition": (13, 2),
    "trend": (11, 2),
    "unanswerable": (24, 4),
}


def split(sheets, n_eval, n_dev, qtype):
    if len(sheets) < n_eval + n_dev:
        raise SystemExit(f"{qtype}: only {len(sheets)} fact sheets, need {n_eval + n_dev}")
    return sheets[:n_eval], sheets[n_eval:n_eval + n_dev]


def build_sheets(ctx):
    ev, dv = {}, {}
    for qtype, (ne, nd) in PLAN.items():
        if qtype == "multi_condition":
            s = F.gen_multi_condition(ctx, n_order=8, n_summary=7)
            orders = [x for x in s if x.subtype.startswith("order")]
            summ = [x for x in s if x.subtype.startswith("summary")]
            ev[qtype] = orders[:7] + summ[:6]
            dv[qtype] = orders[7:8] + summ[6:7]
        elif qtype == "profit_related":
            s = F.gen_profit_related(ctx, n_summary=9, n_order=4)
            summ = [x for x in s if not x.subtype.startswith("order")]
            orders = [x for x in s if x.subtype.startswith("order")]
            ev[qtype] = summ[:8] + orders[:3]
            dv[qtype] = summ[8:9] + orders[3:4]
        elif qtype == "unanswerable":
            s = F.gen_unanswerable(ctx, n_attr=14, n_entity=14)
            attr = [x for x in s if x.unanswerable_kind == "absent_attribute"]
            ent = [x for x in s if x.unanswerable_kind == "absent_entity"]
            if len(attr) < 14 or len(ent) < 14:
                raise SystemExit(f"unanswerable: {len(attr)} attribute / {len(ent)} entity sheets, need 14/14")
            ev[qtype] = attr[:12] + ent[:12]
            dv[qtype] = attr[12:14] + ent[12:14]
        else:
            gen = {"direct_factual": F.gen_direct_factual, "comparative": F.gen_comparative,
                   "category_level": F.gen_category_level, "geographic": F.gen_geographic,
                   "risk_explanation": F.gen_risk_explanation, "trend": F.gen_trend}[qtype]
            ev[qtype], dv[qtype] = split(gen(ctx, ne + nd), ne, nd, qtype)
        if len(ev[qtype]) != ne or len(dv[qtype]) != nd:
            raise SystemExit(f"{qtype}: got {len(ev[qtype])}/{len(dv[qtype])}, need {ne}/{nd}")

    eval_sheets, dev_sheets = [], []
    for qtype in PLAN:
        eval_sheets += ev[qtype]
        dev_sheets += dv[qtype]
    for i, s in enumerate(eval_sheets, 1):
        s.split, s.qid = "eval", f"Q{i:03d}"
    for i, s in enumerate(dev_sheets, 1):
        s.split, s.qid = "dev", f"D{i:03d}"

    # Disjointness: no identical (evidence, focus) pair in both splits
    key = lambda s: (tuple(s.evidence_doc_ids), s.subtype, tuple(map(tuple, s.context)))  # noqa: E731
    overlap = {key(s) for s in eval_sheets} & {key(s) for s in dev_sheets}
    if overlap:
        raise SystemExit(f"dev/eval overlap: {overlap}")
    return eval_sheets, dev_sheets


def check_evidence(sheets, docs):
    """Every answer fact's evidence snippet must literally occur in an evidence doc."""
    for s in sheets:
        if not s.answerable:
            continue
        if len(s.snippets) != len(s.answer) or not s.answer:
            raise SystemExit(f"{s.qid}: answer facts and evidence snippets are inconsistent")
        text = " ".join(docs[d]["text"] for d in s.evidence_doc_ids)
        for (lab, val), snip in zip(s.answer, s.snippets):
            if snip not in text:
                raise SystemExit(f"{s.qid}: fact '{lab}: {val}' (snippet '{snip}') not in {s.evidence_doc_ids}")


def main():
    cfg = load_config()
    src, kb_dir = cfg["paths"]["golden_source_dir"], cfg["paths"]["kb_dir"]
    out_dir = Path(cfg["paths"]["kb_dir"]).parent / "golden"

    kb_manifest = read_json(kb_dir / "MANIFEST.json")
    if sha256(kb_dir / "documents.jsonl") != kb_manifest["documents.jsonl"]["sha256"]:
        raise SystemExit("documents.jsonl hash mismatch; rerun 02_build_kb.py")

    docs = read_jsonl(kb_dir / "documents.jsonl")
    full = read_golden(src / "golden_source_full.csv")
    orders = read_golden(src / "golden_source_orders.csv")
    ctx = F.Ctx(docs, full, orders, cfg["kb"], cfg["seed"])

    eval_sheets, dev_sheets = build_sheets(ctx)
    check_evidence(eval_sheets + dev_sheets, ctx.docs)
    print(f"fact sheets: eval {len(eval_sheets)}, dev {len(dev_sheets)}")

    strip_names = sorted(
        {n for n in set(full["product_name"]) | set(full["category_name"]) | set(full["department_name"])
         | set(full["order_city"]) | set(full["order_state"]) if any(ch.isdigit() for ch in n)},
        key=len, reverse=True)

    client = GeminiClient()
    print(f"authoring with {client.model} using {len(client.clients)} key(s) ...")
    results = author_all(client, eval_sheets + dev_sheets, strip_names, ctx.kb_text_lower)

    pending = [s.qid for s, r in results if r.get("pending")]
    if pending:
        done = len(results) - len(pending)
        raise SystemExit(f"Gemini daily quota reached: {done}/{len(results)} questions authored and cached, "
                         f"{len(pending)} pending. Re-run this script after the quota resets to resume.")

    records = {"eval": [], "dev": []}
    failures, log_rows = [], []
    for s, r in results:
        log_rows.append({"qid": s.qid, "sheet": sheet_dict(s), "ok": r["ok"], "attempts": r["log"]})
        if r["ok"]:
            records[s.split].append(to_record(s, r["output"], r["attempts"], client.model, strip_names))
        else:
            failures.append({"qid": s.qid, "type": s.qtype, "errors": r["log"][-1]["errors"]})

    report = {
        "failures": failures,
        "attempt_histogram": dict(Counter(r["attempts"] for _, r in results)),
        "eval_type_counts": dict(Counter(x["type"] for x in records["eval"])),
        "dev_type_counts": dict(Counter(x["type"] for x in records["dev"])),
    }
    write_json(report, out_dir / "validation_report.json")
    write_jsonl(log_rows, out_dir / "authoring_log.jsonl")
    if failures:
        print(json.dumps(failures, indent=2, ensure_ascii=False)[:4000])
        raise SystemExit(f"{len(failures)} fact sheets failed validation; see validation_report.json")

    h_eval = write_jsonl(records["eval"], out_dir / "golden_eval.jsonl")
    h_dev = write_jsonl(records["dev"], out_dir / "golden_dev.jsonl")
    write_json({
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "author_model": client.model,
        "kb_sha256": kb_manifest["documents.jsonl"]["sha256"],
        "golden_eval.jsonl": {"sha256": h_eval, "n": len(records["eval"]),
                              "answerable": sum(r["answerable"] for r in records["eval"])},
        "golden_dev.jsonl": {"sha256": h_dev, "n": len(records["dev"])},
        "plan": PLAN,
        "attempt_histogram": report["attempt_histogram"],
    }, out_dir / "MANIFEST.json")
    print(f"eval: {report['eval_type_counts']}")
    print(f"attempts: {report['attempt_histogram']}")
    print(f"wrote {out_dir}")


if __name__ == "__main__":
    main()
