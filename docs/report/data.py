"""Collects every number used in the thesis report directly from the experiment artefacts."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd

ORDER = ["naive", "hybrid", "multiquery", "rerank", "baseline", "crag", "hybrid_rerank"]
RAGS = ["naive", "hybrid", "multiquery", "rerank", "crag", "hybrid_rerank"]


def _json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def _jsonl(p: Path):
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def headline(scores: pd.DataFrame, responses: list[dict]) -> pd.DataFrame:
    s = scores.copy()
    s["answerable"] = s["answerable"].astype(bool)
    A, U = s[s.answerable], s[~s.answerable]

    def m(df, c):
        return df.groupby("pipeline")[c].mean().reindex(ORDER)

    g = A.groupby("pipeline")[["grounded_n_supported", "grounded_n_claims"]].sum()
    nd = pd.DataFrame([{"p": r["pipeline"], "n": len(r["retrieved_ids"])} for r in responses]).groupby("p").n.mean()
    rows = {
        "correct (all 120)": m(s, "correct"), "answer_correctness": m(A, "answer_correctness"),
        "faithfulness (NLI)": m(A, "faithfulness"), "grounded faithfulness": m(A, "grounded_faithfulness"),
        "hallucinated (share)": m(A, "hallucinated"),
        "claim halluc. rate": (1 - g.grounded_n_supported / g.grounded_n_claims).reindex(ORDER),
        "ctx recall (RAGAS ID)": m(A, "context_recall"), "ctx precision (RAGAS ID)": m(A, "context_precision"),
        "evidence hit": m(A, "evidence_hit"), "num_precision": m(A, "num_precision"), "num_recall": m(A, "num_recall"),
        "semantic_sim (RAGAS)": m(A, "semantic_similarity"), "ROUGE-L (RAGAS)": m(A, "rouge_l"),
        "BLEU (RAGAS)": m(A, "bleu"),
        "false refusal (96)": m(A, "false_refusal"), "correct refusal (24)": m(U, "correct_refusal"),
        "docs to LLM": nd.reindex(ORDER),
        "latency ms (median)": s.groupby("pipeline")["latency_total_ms"].median().reindex(ORDER),
        "tokens (mean)": m(s, "tokens_total"),
    }
    out = pd.DataFrame(rows).T
    out.loc["faithfulness (NLI)", "baseline"] = float("nan")
    out.loc["claim halluc. rate", "baseline"] = float("nan")
    return out


def load(root: Path, run_id: str) -> dict:
    run = root / "results" / "exp1" / run_id
    D: dict = {"root": root, "run_id": run_id, "run_dir": run}
    gs = _json(root / "data/golden_source/MANIFEST.json")
    D["clean"] = gs["cleaning_log"]
    D["sample"] = {"orders": gs["files"]["golden_source_orders.csv"]["orders"],
                   "rows": gs["files"]["golden_source_orders.csv"]["rows"], "strata": gs["sample_strata"],
                   "seed": gs["seed"]}
    D["kb"] = _json(root / "data/kb/MANIFEST.json")
    D["vs"] = _json(root / "data/vectorstore/MANIFEST.json")
    D["pilot"] = _json(root / "results/pilot/pilot_results.json")
    gm = _json(root / "data/golden/MANIFEST.json")
    D["golden_manifest"] = gm
    ev, dv = _jsonl(root / "data/golden/golden_eval.jsonl"), _jsonl(root / "data/golden/golden_dev.jsonl")
    D["golden_eval"], D["golden_dev"] = ev, dv
    D["eval_types"] = dict(Counter(g["type"] for g in ev))
    D["unans_kinds"] = dict(Counter(g["unanswerable_kind"] for g in ev if not g["answerable"]))
    D["docs"] = {d["doc_id"]: d for d in _jsonl(root / "data/kb/documents.jsonl")}
    resp = _jsonl(run / "responses.jsonl")
    D["responses"] = resp
    scores = pd.read_csv(run / "scores.csv")
    D["scores"] = scores
    D["head"] = headline(scores, resp)
    A = scores[scores.answerable.astype(bool)]
    D["by_type"] = A.groupby(["type", "pipeline"])["correct"].mean().unstack()
    st = run / "stats"
    D["friedman"] = pd.read_csv(st / "A_friedman.csv")
    D["cochran"] = pd.read_csv(st / "A_cochran.csv")
    D["wilcoxon"] = pd.read_csv(st / "A_wilcoxon_holm.csv") if (st / "A_wilcoxon_holm.csv").exists() else pd.DataFrame()
    D["mcnemar"] = pd.read_csv(st / "A_mcnemar_holm.csv") if (st / "A_mcnemar_holm.csv").exists() else pd.DataFrame()
    D["B"] = pd.read_csv(st / "B_rag_vs_baseline.csv")
    crag = [r for r in resp if r["pipeline"] == "crag"]
    gold = {g["qid"]: g for g in ev}
    D["crag_actions"] = pd.crosstab(pd.Series([r["extra"]["crag_action"] for r in crag], name="action"),
                                    pd.Series(["answerable" if gold[r["qid"]]["answerable"] else "unanswerable"
                                               for r in crag], name="question"))
    D["crag_parse_ok"] = sum(r["extra"]["crag_grading_parse_ok"] for r in crag) / len(crag)
    D["audit"] = _json(run / "audit/audit_results.json")
    D["audit_sheet"] = pd.read_csv(run / "audit/faithfulness_audit.csv", encoding="utf-8-sig")
    D["config"] = _json(run / "run_meta.json")["config"]
    # Per-experiment cost breakdown (medians of latency parts, means of tokens by call role).
    lat_cols = [c for c in ["latency_retrieval_ms", "latency_expansion_ms", "latency_rerank_ms",
                            "latency_grading_ms", "latency_generation_ms", "latency_total_ms"] if c in scores]
    tok_cols = [c for c in ["tokens_answer_prompt", "tokens_answer_completion", "tokens_answer_reasoning",
                            "tokens_rewrite_prompt", "tokens_rewrite_completion", "tokens_grade_prompt",
                            "tokens_grade_completion", "tokens_total"] if c in scores]
    D["latency_parts"] = scores.groupby("pipeline")[lat_cols].median().reindex(ORDER)
    D["token_parts"] = scores.groupby("pipeline")[tok_cols].mean().reindex(ORDER)
    D["refused_any"] = scores.groupby("pipeline")["refused"].mean().reindex(ORDER)
    D["rewrite_example"] = next((r for r in resp if r["pipeline"] == "multiquery" and r["extra"].get("rewrites")), None)
    D["n_tests"] = 35
    # Worked example: an answerable multi-condition question where the experiments disagree.
    sc = scores.set_index(["qid", "pipeline"])
    cand = [g["qid"] for g in ev if g["type"] == "multi_condition" and g["answerable"]
            and sc.loc[(g["qid"], "hybrid"), "correct"] == 1 and sc.loc[(g["qid"], "naive"), "correct"] == 0]
    D["example_qid"] = cand[0] if cand else next(g["qid"] for g in ev if g["answerable"])
    extend(D, root, run)
    return D


# ---------------------------------------------------------------- additions for the final report
def _mcnemar_exact(x: pd.Series, y: pd.Series) -> tuple[int, int, float]:
    from scipy.stats import binomtest
    b_ = int(((x == 1) & (y == 0)).sum())
    c_ = int(((x == 0) & (y == 1)).sum())
    p = binomtest(b_, b_ + c_, 0.5).pvalue if b_ + c_ else 1.0
    return b_, c_, float(p)


def environment() -> dict:
    import ctypes
    import importlib.metadata as md
    import os
    import platform
    import sys
    pk = {}
    for name in ["torch", "sentence-transformers", "transformers", "chromadb", "rank-bm25", "ragas", "groq",
                 "google-genai", "pandas", "numpy", "scipy", "statsmodels", "scikit-learn", "matplotlib", "reportlab"]:
        try:
            pk[name] = md.version(name)
        except md.PackageNotFoundError:
            pk[name] = "-"
    ram = None
    try:
        class MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MS()
        m.dwLength = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        ram = m.ullTotalPhys / 1024 ** 3
    except Exception:
        pass
    cpu = platform.processor()
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
        cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
    except Exception:
        pass
    return {"python": sys.version.split()[0], "os": f"{platform.system()} {platform.release()} "
            f"(build {platform.version()})", "cpu": cpu, "cores": os.cpu_count(), "ram_gb": ram, "packages": pk}


def extend(D: dict, root: Path, run: Path):
    s, st = D["scores"], run / "stats"
    D["descriptives"] = pd.read_csv(st / "descriptives.csv")
    D["shapiro"] = _json(st / "shapiro.json")
    D["env"] = environment()

    # Exploration of the full cleaned dataset (all ~180k item rows).
    full = pd.read_csv(root / "data/golden_source/golden_source_full.csv", low_memory=False)
    D["full_cols"] = [(c, str(full[c].dtype), int(full[c].nunique())) for c in full.columns]
    late = full["late_delivery_risk"]
    D["eda"] = {
        "n": len(full), "orders": int(full["order_id"].nunique()), "late_rate": float(late.mean()),
        "by_mode": full.groupby("shipping_mode")["late_delivery_risk"].mean().sort_values(ascending=False),
        "by_market": full.groupby("market")["late_delivery_risk"].mean().sort_values(ascending=False),
        "by_year": full.groupby("order_year")["late_delivery_risk"].mean().sort_index(),
        "by_segment": full.groupby("customer_segment")["late_delivery_risk"].mean().sort_values(ascending=False),
        "status": full["delivery_status"].value_counts(),
        "year_rows": full["order_year"].value_counts().sort_index(),
        "mode_rows": full["shipping_mode"].value_counts(),
        "sched_by_mode": full.groupby("shipping_mode")["days_shipping_scheduled"].mean(),
        "real_by_mode": full.groupby("shipping_mode")["days_shipping_real"].mean(),
        "profit_late": full.groupby("late_delivery_risk")["order_item_profit"].mean(),
        "date_min": str(full["order_date"].min())[:10], "date_max": str(full["order_date"].max())[:10],
    }
    del full

    # Validation cases of the faithfulness measure, read from the test file itself.
    import ast
    tree = ast.parse((root / "tests/test_faithfulness_validation.py").read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CASES")
    D["val_cases"] = [ast.literal_eval(e) for e in node.value.elts]

    # Error analysis counts per RAG system.
    A = s[s.answerable.astype(bool)]
    U = s[~s.answerable.astype(bool)]
    rows = {}
    for c in RAGS:
        a, u = A[A.pipeline == c], U[U.pipeline == c]
        rows[c] = {
            "evidence missed": int((a.evidence_hit == 0).sum()),
            "refused, evidence retrieved": int(((a.false_refusal == 1) & (a.evidence_hit == 1)).sum()),
            "refused, evidence missing": int(((a.false_refusal == 1) & (a.evidence_hit == 0)).sum()),
            "answered, wrong or incomplete": int(((a.false_refusal == 0) & (a.correct == 0)).sum()),
            "answer flagged as hallucinated": int(a.hallucinated.sum()),
            "unanswerable answered": int((u.correct_refusal == 0).sum()),
        }
    D["errors"] = pd.DataFrame(rows)
    D["fr_by_type"] = A[A.false_refusal == 1].groupby(["type", "pipeline"]).size().unstack(fill_value=0) \
        .reindex(columns=RAGS, fill_value=0)

    # Exploratory subgroup tests used for hypotheses H3 and H4 (exact McNemar on the subgroup).
    sc = s.set_index(["qid", "pipeline"])
    def sub(t, metric, x, y):
        q = A[(A.type == t)].qid.unique()
        return _mcnemar_exact(sc.loc[[(i, x) for i in q], metric].reset_index(drop=True),
                              sc.loc[[(i, y) for i in q], metric].reset_index(drop=True)) + (len(q),)
    D["h4_direct"] = sub("direct_factual", "correct", "hybrid", "naive")
    D["h4_hit"] = sub("direct_factual", "evidence_hit", "hybrid", "naive")
    D["h4_multi"] = sub("multi_condition", "correct", "hybrid", "naive")
