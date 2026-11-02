"""Repeated-measures tests and effect sizes (EXPERIMENTAL_DESIGN.md §8).

Continuous: Friedman + Kendall's W -> pairwise Wilcoxon signed-rank (Pratt zeros,
Holm) + matched-pairs rank-biserial r with a bootstrap 95% CI.
Binary: Cochran's Q -> pairwise McNemar (exact if b + c < 25, Holm) + odds ratio
(Haldane +0.5 if b or c = 0) + Cohen's g.
All inputs are wide frames: one row per question (block), one column per condition,
already restricted to complete blocks (listwise deletion).
"""
from __future__ import annotations

from itertools import combinations
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.contingency_tables import cochrans_q, mcnemar
from statsmodels.stats.multitest import multipletests


def complete_blocks(wide: pd.DataFrame) -> pd.DataFrame:
    return wide.dropna(how="any")


def describe(wide: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "n": wide.count(), "mean": wide.mean(), "sd": wide.std(ddof=1), "median": wide.median(),
        "q1": wide.quantile(0.25), "q3": wide.quantile(0.75),
    })


def shapiro(wide: pd.DataFrame) -> dict[str, float | None]:
    out = {}
    for c in wide.columns:
        x = wide[c].dropna()
        out[c] = float(stats.shapiro(x).pvalue) if len(x) >= 3 and x.nunique() > 1 else None
    return out


# ---------------------------------------------------------------- continuous

def friedman(wide: pd.DataFrame) -> dict[str, Any]:
    w = complete_blocks(wide)
    n, k = w.shape
    if n < 2 or (w.nunique(axis=1) <= 1).all():
        return {"n": n, "k": k, "chi2": 0.0, "p": 1.0, "kendall_w": 0.0, "mean_ranks": {}}
    chi2, p = stats.friedmanchisquare(*[w[c].to_numpy() for c in w.columns])
    ranks = w.rank(axis=1, method="average").mean()
    return {"n": n, "k": k, "chi2": float(chi2), "p": float(p), "kendall_w": float(chi2 / (n * (k - 1))),
            "mean_ranks": ranks.round(4).to_dict()}


def rank_biserial(x: np.ndarray, y: np.ndarray) -> float:
    """Matched-pairs rank-biserial r = (W+ - W-) / (W+ + W-); zero differences excluded."""
    d = x - y
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d))
    wp, wm = r[d > 0].sum(), r[d < 0].sum()
    return float((wp - wm) / (wp + wm))


def _bootstrap_ci(x: np.ndarray, y: np.ndarray, fn, n_boot: int = 2000, seed: int = 42) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    vals = np.array([fn(x[i], y[i]) for i in idx])
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def wilcoxon_pairs(wide: pd.DataFrame, pairs: list[tuple[str, str]] | None = None) -> pd.DataFrame:
    w = complete_blocks(wide)
    pairs = pairs or list(combinations(w.columns, 2))
    rows = []
    for a, b in pairs:
        x, y = w[a].to_numpy(float), w[b].to_numpy(float)
        d = x - y
        if np.all(d == 0):
            stat, p = 0.0, 1.0
        else:
            res = stats.wilcoxon(x, y, zero_method="pratt", alternative="two-sided")
            stat, p = float(res.statistic), float(res.pvalue)
        lo, hi = _bootstrap_ci(x, y, rank_biserial)
        rows.append({"a": a, "b": b, "n": len(x), "median_diff": float(np.median(d)), "mean_diff": float(d.mean()),
                     "W": stat, "p": p, "rank_biserial": rank_biserial(x, y), "rb_ci_low": lo, "rb_ci_high": hi})
    df = pd.DataFrame(rows)
    if len(df):
        df["p_holm"] = multipletests(df["p"], method="holm")[1]
        df["significant"] = df["p_holm"] < 0.05
    return df


# ---------------------------------------------------------------- binary

def cochran(wide: pd.DataFrame) -> dict[str, Any]:
    w = complete_blocks(wide).astype(int)
    if len(w) < 2 or (w.nunique(axis=1) <= 1).all():
        return {"n": len(w), "Q": 0.0, "p": 1.0, "rates": w.mean().to_dict()}
    res = cochrans_q(w.to_numpy())
    return {"n": len(w), "Q": float(res.statistic), "p": float(res.pvalue), "rates": w.mean().round(4).to_dict()}


def mcnemar_pairs(wide: pd.DataFrame, pairs: list[tuple[str, str]] | None = None) -> pd.DataFrame:
    w = complete_blocks(wide).astype(int)
    pairs = pairs or list(combinations(w.columns, 2))
    rows = []
    for a, b in pairs:
        x, y = w[a].to_numpy(), w[b].to_numpy()
        b_ = int(((x == 1) & (y == 0)).sum())   # a correct/positive, b not
        c_ = int(((x == 0) & (y == 1)).sum())
        table = [[int(((x == 1) & (y == 1)).sum()), b_], [c_, int(((x == 0) & (y == 0)).sum())]]
        exact = (b_ + c_) < 25
        p = 1.0 if b_ + c_ == 0 else float(mcnemar(table, exact=exact, correction=not exact).pvalue)
        bb, cc = (b_ + 0.5, c_ + 0.5) if (b_ == 0 or c_ == 0) else (b_, c_)
        rows.append({"a": a, "b": b, "n": len(x), "rate_a": float(x.mean()), "rate_b": float(y.mean()),
                     "b_count": b_, "c_count": c_, "exact": exact, "p": p, "odds_ratio": bb / cc,
                     "cohens_g": abs(b_ / (b_ + c_) - 0.5) if b_ + c_ else 0.0})
    df = pd.DataFrame(rows)
    if len(df):
        df["p_holm"] = multipletests(df["p"], method="holm")[1]
        df["significant"] = df["p_holm"] < 0.05
    return df
