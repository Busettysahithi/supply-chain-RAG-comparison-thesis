"""Stage 9: statistical analysis of a scored run (EXPERIMENTAL_DESIGN.md §8).

  python scripts/08_statistics.py RUN_ID

Analysis A (primary, RQ1-RQ3): the 4 RAG architectures against each other.
Analysis B (secondary): each RAG vs the no-retrieval baseline.
Output: results/runs/<run_id>/stats/*.csv, summary.md, figures/*.png
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from ragrisk.config import load_config  # noqa: E402
from ragrisk.experiment import resolve_run_dir  # noqa: E402
from ragrisk.stats import tests as T  # noqa: E402

PRIMARY = ["faithfulness", "context_precision", "context_recall", "answer_correctness", "correct"]

# metric -> question subset ("answerable" | "unanswerable" | "all")
CONTINUOUS_A = {
    "faithfulness": "answerable", "hallucination_rate": "answerable", "grounded_faithfulness": "answerable",
    "answer_relevancy": "answerable", "context_precision": "answerable", "context_recall": "answerable",
    "answer_correctness": "answerable", "num_precision": "answerable", "num_recall": "answerable",
    "citation_validity": "answerable", "citation_support": "answerable", "evidence_recall": "answerable",
    "evidence_mrr": "answerable", "numeric_grounding": "answerable", "context_precision_text": "answerable",
    "context_recall_text": "answerable", "semantic_similarity": "answerable", "rouge_l": "answerable",
    "bleu": "answerable", "string_similarity": "answerable", "latency_total_ms": "all", "latency_retrieval_ms": "all",
    "tokens_total": "all",
}
BINARY_A = {"correct": "all", "hallucinated": "answerable", "decision_correct": "all",
            "correct_refusal": "unanswerable", "false_refusal": "answerable", "evidence_hit": "answerable"}
CONTINUOUS_B = ["answer_correctness", "answer_relevancy", "grounded_faithfulness", "num_precision", "num_recall",
                "semantic_similarity", "rouge_l"]
BINARY_B = {"correct": "all", "hallucinated": "answerable", "decision_correct": "all",
            "correct_refusal": "unanswerable", "false_refusal": "answerable"}


def wide(scores: pd.DataFrame, metric: str, subset: str, conditions: list[str]) -> pd.DataFrame:
    s = scores
    if subset == "answerable":
        s = s[s["answerable"]]
    elif subset == "unanswerable":
        s = s[~s["answerable"]]
    if metric not in s:
        return pd.DataFrame(columns=conditions)
    w = s.pivot_table(index="qid", columns="pipeline", values=metric, aggfunc="first")
    return w.reindex(columns=[c for c in conditions if c in w.columns])


def main():
    run_id = sys.argv[1]
    cfg = load_config()
    run_dir = resolve_run_dir(cfg, run_id)
    out, fig_dir = run_dir / "stats", run_dir / "stats" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    scores = pd.read_csv(run_dir / "scores.csv")
    scores["answerable"] = scores["answerable"].astype(bool)
    present = set(scores["pipeline"])
    rag = [c for c in cfg["metrics"]["rag_conditions"] if c in present]
    base = "baseline"
    allc = rag + [base]

    desc, fried, wil, coch, mcn, shap = [], [], [], [], [], {}
    for m, sub in CONTINUOUS_A.items():
        w = wide(scores, m, sub, allc)
        if w.empty:
            continue
        d = T.describe(w)
        d.insert(0, "metric", m)
        desc.append(d.reset_index(names="pipeline"))
        wr = w[[c for c in rag if c in w]]
        if wr.shape[1] < 2 or T.complete_blocks(wr).empty:
            continue
        shap[m] = T.shapiro(wr)
        f = T.friedman(wr)
        fried.append({"metric": m, "primary": m in PRIMARY, **{k: v for k, v in f.items() if k != "mean_ranks"},
                      "mean_ranks": json.dumps(f["mean_ranks"])})
        if f["p"] < 0.05:
            p = T.wilcoxon_pairs(wr)
            p.insert(0, "metric", m)
            wil.append(p)
    for m, sub in BINARY_A.items():
        w = wide(scores, m, sub, allc)
        if w.empty:
            continue
        rates = w.mean().rename("rate").reset_index()
        rates.insert(0, "metric", m)
        desc.append(rates.rename(columns={"index": "pipeline"}))
        wr = w[[c for c in rag if c in w]]
        if wr.shape[1] < 2 or T.complete_blocks(wr).empty:
            continue
        q = T.cochran(wr)
        coch.append({"metric": m, "primary": m in PRIMARY, "n": q["n"], "Q": q["Q"], "p": q["p"],
                     "rates": json.dumps(q["rates"])})
        if q["p"] < 0.05:
            p = T.mcnemar_pairs(wr)
            p.insert(0, "metric", m)
            mcn.append(p)

    # Analysis B: each RAG vs baseline (Holm across the 4 comparisons per metric)
    b_rows = []
    pairs = [(r, base) for r in rag]
    for m in CONTINUOUS_B:
        w = wide(scores, m, "answerable", allc)
        if base in w and not T.complete_blocks(w).empty:
            p = T.wilcoxon_pairs(w, pairs)
            p.insert(0, "metric", m)
            p.insert(1, "test", "wilcoxon")
            b_rows.append(p)
    for m, sub in BINARY_B.items():
        w = wide(scores, m, sub, allc)
        if base in w and not T.complete_blocks(w).empty:
            p = T.mcnemar_pairs(w, pairs)
            p.insert(0, "metric", m)
            p.insert(1, "test", "mcnemar")
            b_rows.append(p)

    def save(frames, name):
        df = pd.concat(frames, ignore_index=True) if frames and isinstance(frames[0], pd.DataFrame) \
            else pd.DataFrame(frames)
        df.to_csv(out / name, index=False)
        return df

    save(desc, "descriptives.csv")
    d_fried = save(fried, "A_friedman.csv")
    d_wil = save(wil, "A_wilcoxon_holm.csv") if wil else pd.DataFrame()
    d_coch = save(coch, "A_cochran.csv")
    d_mcn = save(mcn, "A_mcnemar_holm.csv") if mcn else pd.DataFrame()
    d_b = save(b_rows, "B_rag_vs_baseline.csv") if b_rows else pd.DataFrame()
    (out / "shapiro.json").write_text(json.dumps(shap, indent=2), encoding="utf-8")
    by_type = scores.groupby(["type", "pipeline"]).mean(numeric_only=True)
    by_type.to_csv(out / "by_question_type.csv")

    # Figures: primary continuous metrics and binary rates
    cont = [m for m in PRIMARY if m in CONTINUOUS_A and m in scores]
    if cont:
        fig, axes = plt.subplots(1, len(cont), figsize=(4.2 * len(cont), 3.8), squeeze=False)
        for ax, m in zip(axes[0], cont):
            w = wide(scores, m, CONTINUOUS_A[m], allc)
            data = [w[c].dropna().to_numpy() for c in w.columns]
            ax.boxplot(data, tick_labels=list(w.columns), showmeans=True)
            ax.set_title(m)
            ax.tick_params(axis="x", rotation=30)
        fig.tight_layout()
        fig.savefig(fig_dir / "primary_metrics_box.png", dpi=150)
        plt.close(fig)
    rates = scores.groupby("pipeline")[[c for c in ["correct", "hallucinated", "refused"] if c in scores]].mean()
    ax = rates.reindex([c for c in allc if c in rates.index]).plot.bar(figsize=(7, 3.8), rot=0)
    ax.set_ylabel("rate")
    ax.figure.tight_layout()
    ax.figure.savefig(fig_dir / "binary_rates.png", dpi=150)
    plt.close(ax.figure)
    lat = scores.groupby("pipeline")["latency_total_ms"].median()
    ax = lat.reindex([c for c in allc if c in lat.index]).plot.bar(figsize=(6, 3.5), rot=0)
    ax.set_ylabel("median total latency (ms)")
    ax.figure.tight_layout()
    ax.figure.savefig(fig_dir / "latency.png", dpi=150)
    plt.close(ax.figure)

    lines = [f"# Statistical summary: run {run_id}", "",
             "## Analysis A: 4 RAG architectures (Friedman / Cochran's Q, alpha = 0.05)", "",
             d_fried.to_markdown(index=False, floatfmt=".4g") if len(d_fried) else "(none)", "",
             d_coch.to_markdown(index=False, floatfmt=".4g") if len(d_coch) else "(none)", "",
             "### Pairwise (Holm-adjusted), only where the omnibus test was significant", "",
             d_wil.to_markdown(index=False, floatfmt=".4g") if len(d_wil) else "(no significant omnibus result)", "",
             d_mcn.to_markdown(index=False, floatfmt=".4g") if len(d_mcn) else "", "",
             "## Analysis B: each RAG vs no-retrieval baseline (Holm across 4)", "",
             d_b.to_markdown(index=False, floatfmt=".4g") if len(d_b) else "(none)", ""]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
