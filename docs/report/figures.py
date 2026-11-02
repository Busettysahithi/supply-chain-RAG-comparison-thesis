"""Figures for the thesis implementation report: result charts and architecture diagrams.

Every chart is drawn from the experiment result files (no hand-typed numbers).
Palette: one fixed, validated categorical colour per experiment (Exp 1 -> Exp 7),
never cycled; values are printed on the marks because three hues are below 3:1
contrast on white (relief rule), and every chart also has a companion table.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ORDER = ["naive", "hybrid", "multiquery", "rerank", "baseline", "crag", "hybrid_rerank"]
SHORT = {"naive": "E1 Naive", "hybrid": "E2 Hybrid", "multiquery": "E3 Multi-Query", "rerank": "E4 Reranking",
         "baseline": "E5 Baseline", "crag": "E6 CRAG", "hybrid_rerank": "E7 Hybrid+Rerank"}
COLOR = {"naive": "#2a78d6", "hybrid": "#eb6834", "multiquery": "#1baf7a", "rerank": "#eda100",
         "baseline": "#4a3aa7", "crag": "#e87ba4", "hybrid_rerank": "#008300"}
TICK = {"naive": "E1\nNaive", "hybrid": "E2\nHybrid", "multiquery": "E3\nMultiQ", "rerank": "E4\nRerank",
        "baseline": "E5\nBaseline", "crag": "E6\nCRAG", "hybrid_rerank": "E7\nHyb+RR"}
LABEL_OFFSET = {"rerank": (6, -12), "hybrid_rerank": (6, 8), "naive": (7, -10), "hybrid": (7, 5)}
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
BLUES = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "figure.dpi": 200, "savefig.dpi": 200, "savefig.bbox": "tight", "legend.frameon": False,
})


def _save(fig, path: Path) -> Path:
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return path


def _bars(ax, values: pd.Series, title: str, fmt: str = "{:.2f}", ylim=(0, 1)):
    conds = [c for c in ORDER if c in values.index and pd.notna(values[c])]
    x = np.arange(len(conds))
    ax.bar(x, [values[c] for c in conds], color=[COLOR[c] for c in conds], width=0.68,
           edgecolor="white", linewidth=1.0)
    for i, c in enumerate(conds):
        ax.text(i, values[c] + (ylim[1] - ylim[0]) * 0.015, fmt.format(values[c]), ha="center", va="bottom",
                fontsize=7.5, color=INK)
    ax.set_xticks(x, [TICK[c] for c in conds], fontsize=7.5)
    ax.set_ylim(*ylim)
    ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    ax.grid(axis="x", visible=False)


# ---------------------------------------------------------------- result charts

def headline_panels(head: pd.DataFrame, out: Path) -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4))
    for ax, (row, title) in zip(axes.flat, [
            ("correct (all 120)", "Correct answers (all 120 questions)"),
            ("answer_correctness", "Answer correctness (96 answerable)"),
            ("faithfulness (NLI)", "Faithfulness to retrieved documents"),
            ("ctx recall (RAGAS ID)", "Context recall (RAGAS, ID-based)")]):
        _bars(ax, head.loc[row], title, ylim=(0, 1.08))
    fig.tight_layout(h_pad=1.6)
    return _save(fig, out)


def retrieval_panels(head: pd.DataFrame, out: Path) -> Path:
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.9))
    for ax, (row, title) in zip(axes, [("evidence hit", "Golden evidence retrieved"),
                                       ("ctx recall (RAGAS ID)", "Context recall"),
                                       ("ctx precision (RAGAS ID)", "Context precision")]):
        _bars(ax, head.loc[row].drop("baseline", errors="ignore"), title, ylim=(0, 1.1))
    fig.tight_layout()
    return _save(fig, out)


def hallucination_panels(head: pd.DataFrame, out: Path) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
    _bars(axes[0], head.loc["faithfulness (NLI)"].drop("baseline", errors="ignore"),
          "Faithfulness (higher is better)", ylim=(0, 1.08))
    _bars(axes[1], head.loc["claim halluc. rate"].drop("baseline", errors="ignore"),
          "Claim-level hallucination rate (lower is better)", ylim=(0, 0.4))
    fig.tight_layout()
    return _save(fig, out)


def refusal_panels(head: pd.DataFrame, out: Path) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
    _bars(axes[0], head.loc["correct refusal (24)"], "Correct refusals (24 unanswerable)", ylim=(0, 1.12))
    _bars(axes[1], head.loc["false refusal (96)"], "Wrong refusals (96 answerable)", ylim=(0, 1.12))
    fig.tight_layout()
    return _save(fig, out)


def type_heatmap(by_type: pd.DataFrame, out: Path) -> Path:
    conds = [c for c in ORDER if c in by_type.columns]
    data = by_type[conds]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("blues", ["#f4f8fd"] + BLUES[1:])
    ax.imshow(data.values, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(conds)), [SHORT[c] for c in conds], fontsize=7.5, rotation=20, ha="right")
    ax.set_yticks(range(len(data.index)), [t.replace("_", " ") for t in data.index], fontsize=8)
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            v = data.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7.5,
                    color="white" if v > 0.6 else INK)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Share of correct answers by question type (answerable questions)", fontsize=9.5, loc="left")
    return _save(fig, out)


def tradeoff_scatter(head: pd.DataFrame, out: Path) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for c in ORDER:
        if c not in head.columns:
            continue
        x, y = head.loc["latency ms (median)", c] / 1000, head.loc["correct (all 120)", c]
        size = head.loc["tokens (mean)", c] / 25
        ax.scatter(x, y, s=size, color=COLOR[c], edgecolor="white", linewidth=1.5, zorder=3)
        ax.annotate(SHORT[c], (x, y), xytext=LABEL_OFFSET.get(c, (7, 4)), textcoords="offset points",
                    fontsize=7.5, color=INK)
    ax.set_xlabel("Median time per answer (seconds)")
    ax.set_ylabel("Correct answers (share)")
    ax.set_ylim(0, 0.95)
    ax.set_xlim(0, max(head.loc["latency ms (median)"]) / 1000 * 1.25)
    ax.set_title("Quality against cost (marker area = mean tokens per answer)", fontsize=9.5, loc="left")
    return _save(fig, out)


def pilot_bars(pilot: dict, out: Path) -> Path:
    models = list(pilot["embedding"])
    rec = [pilot["embedding"][m]["naive"]["evidence_recall"] for m in models]
    mrr = [pilot["embedding"][m]["naive"]["evidence_mrr"] for m in models]
    x = np.arange(len(models))
    fig, ax = plt.subplots(figsize=(6.0, 2.8))
    ax.bar(x - 0.18, rec, 0.34, color="#2a78d6", label="Evidence recall@5", edgecolor="white")
    ax.bar(x + 0.18, mrr, 0.34, color="#eb6834", label="MRR", edgecolor="white")
    for i in range(len(models)):
        ax.text(i - 0.18, rec[i] + 0.02, f"{rec[i]:.2f}", ha="center", fontsize=7.5)
        ax.text(i + 0.18, mrr[i] + 0.02, f"{mrr[i]:.2f}", ha="center", fontsize=7.5)
    ax.set_xticks(x, models, fontsize=8)
    ax.set_ylim(0, 1.15)
    ax.legend(loc="upper left", fontsize=7.5, ncol=2)
    ax.grid(axis="x", visible=False)
    ax.set_title("Pilot: Naive retrieval with each embedding model (20 pilot questions)", fontsize=9.5, loc="left")
    return _save(fig, out)


def counts_bar(counts: dict[str, int], title: str, out: Path, color: str = "#2a78d6") -> Path:
    labels = list(counts)
    vals = [counts[k] for k in labels]
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    y = np.arange(len(labels))
    ax.barh(y, vals, color=color, edgecolor="white", height=0.66)
    for i, v in enumerate(vals):
        ax.text(v + max(vals) * 0.01, i, str(v), va="center", fontsize=7.5)
    ax.set_yticks(y, [lab.replace("_", " ") for lab in labels], fontsize=8)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(vals) * 1.15)
    ax.set_title(title, fontsize=9.5, loc="left")
    return _save(fig, out)


def confusion_matrix(conf: dict, out: Path) -> Path:
    tp = conf["manual_unsupported&metric_unsupported (TP)"]
    fp = conf["manual_supported&metric_unsupported (FP)"]
    fn = conf["manual_unsupported&metric_supported (FN)"]
    tn = conf["manual_supported&metric_supported (TN)"]
    m = np.array([[tp, fn], [fp, tn]])
    fig, ax = plt.subplots(figsize=(3.6, 2.8))
    ax.imshow(m, cmap="Greys", vmin=0, vmax=max(m.max(), 1) * 1.6)
    labels = [["caught (TP)", "missed (FN)"], ["false alarm (FP)", "agreed (TN)"]]
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{m[i, j]}\n{labels[i][j]}", ha="center", va="center", fontsize=8.5, color=INK)
    ax.set_xticks([0, 1], ["metric: unsupported", "metric: supported"], fontsize=8)
    ax.set_yticks([0, 1], ["label: unsupported", "label: supported"], fontsize=8)
    ax.grid(False)
    ax.set_title("Faithfulness metric vs manual labels (n = 30)", fontsize=9.5, loc="left")
    return _save(fig, out)


# ---------------------------------------------------------------- diagrams

def _box(ax, x, y, w, h, text, fc="#f2f1ee", ec="#8a8984", fs=7.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02", fc=fc, ec=ec, lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK,
            fontweight="bold" if bold else "normal", wrap=True)


def _arrow(ax, x1, y1, x2, y2, color="#52514e"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, lw=0.9, color=color))


def _canvas(w=7.4, h=2.4):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(-0.03, 1.03)   # margin so rounded box edges are not clipped
    ax.set_ylim(-0.03, 1.03)
    ax.axis("off")
    return fig, ax


def pipeline_diagram(out: Path) -> Path:
    fig, ax = _canvas(7.4, 3.3)
    top = [("Raw DataCo CSV\n180,519 rows x 53 cols", 0.01), ("Cleaning +\nvalidation", 0.205),
           ("Golden sources\n(full data + 50 orders)", 0.40), ("Knowledge base\n100 documents", 0.595),
           ("Embeddings (e5) +\nChroma + BM25", 0.79)]
    for t, x in top:
        _box(ax, x, 0.68, 0.18, 0.24, t)
    for i in range(len(top) - 1):
        _arrow(ax, top[i][1] + 0.18, 0.80, top[i + 1][1], 0.80)
    _box(ax, 0.40, 0.36, 0.18, 0.22, "Golden questions\n120 eval + 20 pilot\n(Gemini + code checks)")
    _arrow(ax, 0.49, 0.68, 0.49, 0.58)
    _arrow(ax, 0.685, 0.68, 0.56, 0.58)
    _box(ax, 0.62, 0.36, 0.17, 0.22, "Pilot (20 questions)\nfreezes settings")
    _arrow(ax, 0.88, 0.68, 0.78, 0.58)
    bottom = [("7 experiments\n(6 RAGs + baseline)\nGPT-OSS 120B", 0.10, "#fdeee8"),
              ("840 answers\n(responses.jsonl)", 0.31, "#f2f1ee"),
              ("Evaluation\n(no LLM judge)", 0.52, "#f2f1ee"),
              ("Statistics\nA: RAG vs RAG\nB: RAG vs baseline", 0.73, "#f2f1ee")]
    for t, x, fc in bottom:
        _box(ax, x, 0.04, 0.18, 0.24, t, fc=fc)
    for i in range(len(bottom) - 1):
        _arrow(ax, bottom[i][1] + 0.18, 0.16, bottom[i + 1][1], 0.16)
    _arrow(ax, 0.49, 0.36, 0.22, 0.28)
    _arrow(ax, 0.70, 0.36, 0.22, 0.28)
    return _save(fig, out)


ARCH = {
    "naive": [["Question", "Embed\n(e5-base-v2)", "Dense search\ntop-5 (cosine)", "Prompt\n+ 5 docs", "GPT-OSS 120B\nanswer"]],
    "hybrid": [["Question", "Dense top-20", "RRF fusion\n1/(60+rank)", "Top-5", "GPT-OSS 120B\nanswer"],
               ["", "BM25 top-20", "", "", ""]],
    "multiquery": [["Question", "GPT-OSS:\n3 rewrites", "Dense top-5\nper query (x4)", "Merge by\nmax score", "Top-5 ->\nGPT-OSS answer"]],
    "rerank": [["Question", "Dense top-20", "Cross-encoder\nscores pairs", "Top-5 by\nrerank score", "GPT-OSS 120B\nanswer"]],
    "baseline": [["Question", "No retrieval", "Prompt says:\n'No documents'", "GPT-OSS 120B\nanswer", ""]],
    "crag": [["Question", "Dense top-10", "GPT-OSS grades\neach document", "Relevant ->\nkeep them", "GPT-OSS 120B\nanswer"],
             ["", "", "None relevant:\nrewrite + hybrid\nsearch + re-grade", "Nothing usable\n-> no documents\n(refuse)", ""]],
    "hybrid_rerank": [["Question", "Dense top-20", "RRF fusion\n-> top-20", "Cross-encoder\n-> top-5", "GPT-OSS 120B\nanswer"],
                      ["", "BM25 top-20", "", "", ""]],
}


def architecture_diagram(cond: str, out: Path) -> Path:
    rows = ARCH[cond]
    fig, ax = _canvas(7.2, 1.25 if len(rows) == 1 else 2.0)
    n = 5
    w, gap = 0.165, (1 - 5 * 0.165) / 4
    ys = [0.30] if len(rows) == 1 else [0.56, 0.06]
    h = 0.42 if len(rows) == 1 else 0.36
    accent = COLOR[cond]
    for r, row in enumerate(rows):
        for i, t in enumerate(row):
            if not t:
                continue
            x = i * (w + gap)
            fc = "#ffffff" if i in (0, n - 1) else "#f2f1ee"
            _box(ax, x, ys[r], w, h, t, fc=fc, ec=accent if 0 < i < n - 1 else "#8a8984")
            nxt = i + 1
            if r == 0 and nxt < n and row[nxt]:
                _arrow(ax, x + w, ys[r] + h / 2, nxt * (w + gap), ys[r] + h / 2)
    if len(rows) > 1:
        if cond in ("hybrid", "hybrid_rerank"):   # second retrieval leg feeds the fusion box
            _arrow(ax, 0 + w / 2, ys[0], 1 * (w + gap), ys[1] + h / 2)
            _arrow(ax, 1 * (w + gap) + w, ys[1] + h / 2, 2 * (w + gap) + w / 2, ys[0])
        else:                                     # CRAG corrective branch
            _arrow(ax, 2 * (w + gap) + w / 2, ys[0], 2 * (w + gap) + w / 2, ys[1] + h)
            _arrow(ax, 2 * (w + gap) + w, ys[1] + h / 2, 3 * (w + gap), ys[1] + h / 2)
            _arrow(ax, 2 * (w + gap) + w, ys[1] + h * 0.85, 3 * (w + gap) + w * 0.2, ys[0])
    return _save(fig, out)


def evaluation_diagram(out: Path) -> Path:
    fig, ax = _canvas(7.4, 2.5)
    _box(ax, 0.0, 0.38, 0.15, 0.26, "Answer +\nretrieved docs\n+ golden record")
    rows = [("Deterministic metrics\ncorrectness, numbers,\ncitations, refusal", 0.70),
            ("RAGAS non-LLM metrics\nID-based context P/R,\nsemantic sim, ROUGE, BLEU", 0.38),
            ("Faithfulness\nNLI classifier + number\ncheck + comparison rules", 0.06)]
    for t, y in rows:
        _box(ax, 0.24, y, 0.25, 0.26, t)
        _arrow(ax, 0.15, 0.51, 0.24, y + 0.13)
    _box(ax, 0.58, 0.38, 0.16, 0.26, "scores.csv\n(one row per\nquestion x exp.)")
    for _, y in rows:
        _arrow(ax, 0.49, y + 0.13, 0.58, 0.51)
    _box(ax, 0.82, 0.38, 0.17, 0.26, "Friedman, Wilcoxon,\nCochran's Q, McNemar\n+ effect sizes")
    _arrow(ax, 0.74, 0.51, 0.82, 0.51)
    return _save(fig, out)


# ---------------------------------------------------------------- data exploration and CRAG decisions

def single_bars(values: pd.Series, title: str, out: Path, fmt: str = "{:.1f}%", scale: float = 100,
                ylabel: str = "", color: str = "#2a78d6", ref: float | None = None, ref_label: str = "") -> Path:
    """One series, one hue (no legend needed); values printed on the bars."""
    fig, ax = plt.subplots(figsize=(6.4, 2.7))
    x = np.arange(len(values))
    ax.bar(x, values.values * scale, color=color, width=0.62, edgecolor="white")
    for i, v in enumerate(values.values * scale):
        ax.text(i, v + max(values.values * scale) * 0.015, fmt.format(v), ha="center", va="bottom", fontsize=7.5)
    if ref is not None:
        ax.axhline(ref * scale, color=INK2, lw=0.9, ls="--")
        ax.text(len(values) - 0.5, ref * scale, f" {ref_label}", va="bottom", ha="right", fontsize=7.5, color=INK2)
    ax.set_xticks(x, [str(i) for i in values.index], fontsize=8)
    ax.set_ylim(0, max(values.values * scale) * 1.18)
    ax.set_ylabel(ylabel)
    ax.grid(axis="x", visible=False)
    ax.set_title(title, fontsize=9.5, loc="left")
    return _save(fig, out)


def crag_actions_chart(ct: pd.DataFrame, out: Path) -> Path:
    order = [a for a in ["correct", "corrected", "ambiguous", "incorrect"] if a in ct.index]
    cols = [c for c in ["answerable", "unanswerable"] if c in ct.columns]
    x = np.arange(len(order))
    w = 0.36
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for j, (col, color) in enumerate(zip(cols, ["#2a78d6", "#eb6834"])):
        vals = [int(ct.loc[a, col]) for a in order]
        ax.bar(x + (j - 0.5) * w, vals, w, color=color, edgecolor="white", label=f"{col} questions")
        for i, v in enumerate(vals):
            ax.text(x[i] + (j - 0.5) * w, v + 1, str(v), ha="center", fontsize=7.5)
    ax.set_xticks(x, order, fontsize=8.5)
    ax.set_ylabel("Questions")
    ax.legend(fontsize=7.5, loc="upper right")
    ax.grid(axis="x", visible=False)
    ax.set_title("Exp 6 (CRAG): decisions of the retrieval evaluator", fontsize=9.5, loc="left")
    return _save(fig, out)
