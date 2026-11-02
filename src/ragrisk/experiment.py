"""Shared experiment plumbing used by every Exp 1 entry point (full run and single-question trace):
pre-flight artefact checks, generator selection, and full scoring (deterministic + RAGAS)."""
from __future__ import annotations

from typing import Any

import pandas as pd

from ragrisk.eval.evaluate import custom_scores, merge_eval
from ragrisk.eval.run_pipelines import MockGenerator
from ragrisk.io_utils import read_golden, read_json, read_jsonl, sha256

LABELS = {"naive": "RAG 1 - Naive", "hybrid": "RAG 2 - Hybrid", "multiquery": "RAG 3 - Multi-Query",
          "rerank": "RAG 4 - Reranking", "baseline": "Baseline - no retrieval",
          "crag": "RAG 5 - Corrective RAG", "hybrid_rerank": "RAG 6 - Hybrid + Reranking"}
# Each condition is reported as its own experiment (Exp 1-7).
EXPERIMENTS = {"naive": "Exp 1", "hybrid": "Exp 2", "multiquery": "Exp 3", "rerank": "Exp 4",
               "baseline": "Exp 5", "crag": "Exp 6", "hybrid_rerank": "Exp 7"}
ALL_CONDITIONS = list(LABELS)


def preflight(cfg: dict[str, Any], split: str) -> dict[str, Any]:
    """Refuse to run on stale or modified artefacts."""
    p = cfg["paths"]
    kb_m = read_json(p["kb_dir"] / "MANIFEST.json")
    gold_m = read_json(p["golden_dir"] / "MANIFEST.json")
    vs_m = read_json(p["vectorstore_dir"] / "MANIFEST.json")
    kb_hash = sha256(p["kb_dir"] / "documents.jsonl")
    golden_path = p["golden_dir"] / f"golden_{split}.jsonl"
    checks = {
        "kb_matches_manifest": kb_hash == kb_m["documents.jsonl"]["sha256"],
        "golden_built_on_this_kb": gold_m["kb_sha256"] == kb_hash,
        "index_built_on_this_kb": vs_m["kb_sha256"] == kb_hash,
        "golden_matches_manifest": sha256(golden_path) == gold_m[golden_path.name]["sha256"],
        "config_frozen_by_pilot": cfg["frozen"],
    }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        raise SystemExit(f"pre-flight failed: {bad}")
    return {"kb_sha256": kb_hash, "golden_sha256": sha256(golden_path), "checks": checks}


def resolve_run_dir(cfg: dict[str, Any], run: str):
    """Accept a run directory path, or a run_id under results/exp1/ or results/runs/."""
    from pathlib import Path

    for cand in (Path(run), cfg["paths"]["results_dir"] / "exp1" / run, cfg["paths"]["results_dir"] / "runs" / run):
        if (cand / "responses.jsonl").exists():
            return cand
    raise SystemExit(f"run not found: {run}")


def make_generator(name: str, cfg: dict[str, Any]):
    if name == "groq":
        from ragrisk.llm.groq_client import GroqClient
        return GroqClient(cfg["generator"])
    if name == "gemini":
        from ragrisk.llm.gemini_generator import GeminiStandInGenerator
        return GeminiStandInGenerator(temperature=cfg["generator"]["temperature"])
    return MockGenerator()


def strip_names(cfg: dict[str, Any]) -> list[str]:
    """Entity names containing digits (products, cities); removed before number extraction."""
    full = read_golden(cfg["paths"]["golden_source_dir"] / "golden_source_full.csv")
    names = set(full["product_name"]) | set(full["category_name"]) | set(full["order_city"]) | set(full["order_state"])
    return sorted({n for n in names if any(c.isdigit() for c in n)}, key=len, reverse=True)


def load_docs(cfg: dict[str, Any]) -> dict[str, dict]:
    return {d["doc_id"]: d for d in read_jsonl(cfg["paths"]["kb_dir"] / "documents.jsonl")}


def score_responses(responses: list[dict], golden: dict[str, dict], cfg: dict[str, Any],
                    ragas: bool, conditions: list[str]) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Deterministic metrics for every row, plus the non-LLM RAGAS / NLI metrics when ragas=True.
    No LLM is used as a judge. Returns (scores, status)."""
    docs = load_docs(cfg)
    names = strip_names(cfg)
    scores = custom_scores(responses, golden, docs, cfg, names)
    status: dict[str, Any] = {"ragas": ragas}
    if not ragas:
        return scores, status

    from ragrisk.eval.ragas_eval import NonLLMEvaluator
    from ragrisk.index.embed import get_embedder

    evaluator = NonLLMEvaluator(cfg["evaluation"], get_embedder(cfg["embedding"]["model"]), names)
    judged, st = evaluator.score(responses, golden, docs, [c for c in conditions if c != "baseline"])
    status.update(st)
    status["complete"] = all(
        n == 0 for c, n in st.get("failed_cells", {}).items()
        if c in ("context_precision", "context_recall", "semantic_similarity", "rouge_l", "bleu"))
    return merge_eval(scores, judged), status
