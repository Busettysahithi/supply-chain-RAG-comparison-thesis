"""Stage 8: score a run (deterministic metrics + non-LLM RAGAS metrics + NLI faithfulness; no LLM judge).

  python scripts/07_evaluate.py RUN_ID
  python scripts/07_evaluate.py RUN_ID --no-ragas     # deterministic metrics only (no API)

Output: results/runs/<run_id>/scores.csv (one row per qid x pipeline) + eval_meta.json.
NLI scores are cached on disk, so re-scoring a run is fast and identical.
"""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from ragrisk.config import load_config  # noqa: E402
from ragrisk.experiment import resolve_run_dir, score_responses  # noqa: E402
from ragrisk.io_utils import read_json, read_jsonl, write_json  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_id")
    ap.add_argument("--no-ragas", action="store_true")
    args = ap.parse_args()

    cfg = load_config()
    run_dir = resolve_run_dir(cfg, args.run_id)
    meta = read_json(run_dir / "run_meta.json")
    conditions = meta.get("conditions", cfg["metrics"]["conditions"])
    responses = read_jsonl(run_dir / "responses.jsonl")
    golden = {g["qid"]: g for g in read_jsonl(cfg["paths"]["golden_dir"] / f"golden_{meta['split']}.jsonl")}

    expected = {(q, p) for q in golden for p in conditions} if not meta.get("mock") else None
    got = {(r["qid"], r["pipeline"]) for r in responses}
    if expected and got != expected:
        print(f"WARNING: run incomplete: {len(expected - got)} (qid, pipeline) pairs missing")

    scores, ragas_status = score_responses(responses, golden, cfg, ragas=not args.no_ragas,
                                           conditions=conditions)
    scores = scores.sort_values(["qid", "pipeline"]).reset_index(drop=True)
    scores.to_csv(run_dir / "scores.csv", index=False)
    write_json({"evaluated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "ragas": not args.no_ragas, "evaluation": cfg["evaluation"], "ragas_status": ragas_status,
                "n_rows": len(scores)}, run_dir / "eval_meta.json")
    summary = scores.groupby("pipeline").mean(numeric_only=True)
    cols = [c for c in ["correct", "answer_correctness", "faithfulness", "grounded_faithfulness",
                        "context_precision", "context_recall", "answer_relevancy", "evidence_recall",
                        "num_precision", "refused", "latency_total_ms"] if c in summary]
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(summary[cols].round(3))


if __name__ == "__main__":
    main()
