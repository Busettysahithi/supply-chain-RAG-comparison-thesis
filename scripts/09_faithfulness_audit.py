"""Audit of the non-LLM faithfulness metric against manual claim labels.

  python scripts/09_faithfulness_audit.py sample  RUN_ID [--n 30]   # draw a stratified claim sample
  python scripts/09_faithfulness_audit.py compute RUN_ID            # metric accuracy vs the labels

`sample` writes results/exp1/<run>/audit/faithfulness_audit.csv (+ .md for reading). Each row is one
answer claim (RAG conditions, answerable questions, answered) with its golden evidence text and the
metric's verdict against that evidence (evidence-grounded faithfulness). Half the sample is drawn from
claims the metric judged SUPPORTED and half from UNSUPPORTED, spread over experiments, seed fixed.

The annotator fills `label` (supported / unsupported) and `label_notes`, judging only whether the
claim is entailed by the evidence text. `compute` then reports accuracy, precision / recall / F1 for
detecting unsupported claims (hallucination detection), Cohen's kappa and the confusion matrix.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from ragrisk.config import load_config  # noqa: E402
from ragrisk.experiment import EXPERIMENTS, LABELS, load_docs, resolve_run_dir, strip_names  # noqa: E402
from ragrisk.io_utils import read_jsonl  # noqa: E402


def sample(run_dir: Path, cfg: dict, n: int, seed: int) -> None:
    from ragrisk.eval.ragas_eval import NLIFaithfulness
    from ragrisk.index.embed import get_embedder

    docs = load_docs(cfg)
    golden = {g["qid"]: g for g in read_jsonl(cfg["paths"]["golden_dir"] / "golden_eval.jsonl")}
    e = cfg["evaluation"]
    nli = NLIFaithfulness(e["nli_model"], e["entailment_threshold"], strip_names(cfg),
                          get_embedder(cfg["embedding"]["model"]), top_m=e["evidence_sentences_per_doc"],
                          cross_m=e["evidence_sentences_cross_doc"])
    rows = []
    for r in read_jsonl(run_dir / "responses.jsonl"):
        g = golden[r["qid"]]
        if r["pipeline"] == "baseline" or not g["answerable"] or r["refused"]:
            continue
        ev_ids = g["evidence_doc_ids"]
        for k, v in enumerate(nli.claim_verdicts(r["answer"], [docs[d]["text"] for d in ev_ids])):
            rows.append({"experiment": f"{EXPERIMENTS[r['pipeline']]} {LABELS[r['pipeline']]}",
                         "pipeline": r["pipeline"], "qid": r["qid"], "question_type": g["type"],
                         "question": g["question"], "claim_no": k + 1, "claim": v["claim"],
                         "evidence_doc_ids": ";".join(ev_ids),
                         "evidence_text": "\n\n".join(docs[d]["text"] for d in ev_ids),
                         "metric_verdict": "supported" if v["supported"] else "unsupported",
                         "metric_route": v["route"] or "", "best_entailment": v["best_entailment"]})
    pool = pd.DataFrame(rows)
    rng = np.random.default_rng(seed)
    picked = []
    for verdict in ("supported", "unsupported"):
        sub = pool[pool.metric_verdict == verdict]
        groups = {p: sub[sub.pipeline == p].sample(frac=1, random_state=int(rng.integers(1e9)))
                  for p in sorted(sub.pipeline.unique())}
        want, i = n // 2, 0
        while len([x for x in picked if x["metric_verdict"] == verdict]) < want and any(len(g) > i for g in groups.values()):
            for g in groups.values():
                if len(g) > i and len([x for x in picked if x["metric_verdict"] == verdict]) < want:
                    picked.append(g.iloc[i].to_dict())
            i += 1
    out = pd.DataFrame(picked).sample(frac=1, random_state=seed).reset_index(drop=True)  # hide verdict order
    out.insert(0, "audit_id", [f"A{i + 1:02d}" for i in range(len(out))])
    out["label"], out["label_notes"], out["annotator"] = "", "", ""
    audit = run_dir / "audit"
    audit.mkdir(exist_ok=True)
    out.to_csv(audit / "faithfulness_audit.csv", index=False, encoding="utf-8-sig")
    pool.groupby(["pipeline", "metric_verdict"]).size().unstack(fill_value=0).to_csv(audit / "claim_pool_counts.csv")
    md = ["# Faithfulness metric audit sheet", "",
          "Label each claim **supported** if the evidence text entails it (all facts and numbers, correct entity), "
          "otherwise **unsupported**. Judge against the evidence only - not general knowledge.", ""]
    for _, x in out.iterrows():
        md += [f"## {x.audit_id} - {x.experiment} - {x.qid} ({x.question_type})", "",
               f"**Question:** {x.question}", "", f"**Claim:** {x.claim}", "",
               f"**Evidence ({x.evidence_doc_ids}):**", "", *[f"> {p}" for p in x.evidence_text.split("\n\n")], "",
               "**Label:** ______  **Notes:** ______", ""]
    (audit / "faithfulness_audit.md").write_text("\n".join(md), encoding="utf-8")
    print(f"claim pool: {len(pool)} claims; sampled {len(out)} -> {audit / 'faithfulness_audit.csv'}")


def cohen_kappa(a: list[str], b: list[str]) -> float:
    labels = sorted(set(a) | set(b))
    po = np.mean([x == y for x, y in zip(a, b)])
    pe = sum((a.count(lab) / len(a)) * (b.count(lab) / len(b)) for lab in labels)
    return float((po - pe) / (1 - pe)) if pe < 1 else 1.0


def compute(run_dir: Path) -> None:
    df = pd.read_csv(run_dir / "audit" / "faithfulness_audit.csv", encoding="utf-8-sig")
    df = df[df["label"].astype(str).str.strip().str.lower().isin(["supported", "unsupported"])]
    if df.empty:
        raise SystemExit("no labelled rows (fill the 'label' column with supported / unsupported)")
    y = df["label"].str.strip().str.lower().tolist()          # reference (manual)
    m = df["metric_verdict"].str.strip().str.lower().tolist()  # metric
    tp = sum(a == "unsupported" and b == "unsupported" for a, b in zip(y, m))  # hallucination caught
    fp = sum(a == "supported" and b == "unsupported" for a, b in zip(y, m))    # false alarm
    fn = sum(a == "unsupported" and b == "supported" for a, b in zip(y, m))    # missed hallucination
    tn = sum(a == "supported" and b == "supported" for a, b in zip(y, m))
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    res = {"n_labelled": len(df), "accuracy": (tp + tn) / len(df), "precision_unsupported": prec,
           "recall_unsupported": rec, "f1_unsupported": 2 * prec * rec / (prec + rec) if prec + rec else float("nan"),
           "cohen_kappa": cohen_kappa(y, m),
           "confusion": {"manual_unsupported&metric_unsupported (TP)": tp, "manual_supported&metric_unsupported (FP)": fp,
                         "manual_unsupported&metric_supported (FN)": fn, "manual_supported&metric_supported (TN)": tn},
           "annotators": sorted(df["annotator"].dropna().astype(str).unique().tolist())}
    by_route = df.assign(agree=[a == b for a, b in zip(y, m)]).groupby(df["metric_route"].fillna("none"))["agree"].mean()
    res["agreement_by_metric_route"] = by_route.round(3).to_dict()
    (run_dir / "audit" / "audit_results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    disagree = df[[a != b for a, b in zip(y, m)]][["audit_id", "experiment", "claim", "metric_verdict", "label", "label_notes"]]
    lines = ["# Faithfulness metric audit - results", "",
             f"- labelled claims: {res['n_labelled']} (annotator: {', '.join(res['annotators'])})",
             f"- accuracy: {res['accuracy']:.3f}", f"- Cohen's kappa: {res['cohen_kappa']:.3f}",
             f"- hallucination detection: precision {prec:.3f}, recall {rec:.3f}, F1 {res['f1_unsupported']:.3f}", "",
             "| | metric: unsupported | metric: supported |", "|---|---|---|",
             f"| manual: unsupported | {tp} (TP) | {fn} (FN) |", f"| manual: supported | {fp} (FP) | {tn} (TN) |", "",
             "## Disagreements", "", disagree.to_markdown(index=False) if len(disagree) else "(none)"]
    (run_dir / "audit" / "audit_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(res, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["sample", "compute"])
    ap.add_argument("run_id")
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    cfg = load_config()
    run_dir = resolve_run_dir(cfg, args.run_id)
    sample(run_dir, cfg, args.n, cfg["seed"]) if args.action == "sample" else compute(run_dir)


if __name__ == "__main__":
    main()
