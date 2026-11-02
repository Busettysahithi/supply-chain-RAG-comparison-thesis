"""Exp 1: end-to-end RAG comparison (question -> retrieval -> LLM answer -> metrics -> saved results).

Conditions: naive (RAG 1), hybrid (RAG 2), multiquery (RAG 3), rerank (RAG 4), baseline (no retrieval).

Examples
  # 5-question end-to-end test on the DEV set (default), RAG 1-3 + baseline, Gemini stand-in generator
  python experiments/exp1_main_comparison/run_exp1.py --generator gemini

  # same test with the real generator (needs GROQ_API_KEY)
  python experiments/exp1_main_comparison/run_exp1.py --generator groq

  # full experiment: all 120 eval questions, all 5 conditions, GPT-OSS 120B, RAGAS
  python experiments/exp1_main_comparison/run_exp1.py --split eval --all-questions \
      --conditions naive hybrid multiquery rerank baseline --generator groq --ragas

Outputs: results/exp1/<run_id>/
  run_meta.json           settings, hashes, generator, question IDs
  responses.jsonl         raw per-(question, condition) records (everything the pipeline produced)
  results.csv             one flat row per (question, condition): question, reference, retrieved docs,
                          LLM answer, all metric values, latency, tokens
  summary_by_condition.csv
  per_question/<qid>.md   side-by-side view of every condition for one question
  report.md               overview
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from ragrisk.config import config_hash, load_config  # noqa: E402
from ragrisk.eval.run_pipelines import run  # noqa: E402
from ragrisk.experiment import ALL_CONDITIONS, EXPERIMENTS, LABELS, load_docs, make_generator, preflight, score_responses  # noqa: E402
from ragrisk.io_utils import read_jsonl, write_json  # noqa: E402

DEFAULT_TYPES = ["direct_factual", "comparative", "risk_explanation", "multi_condition", "unanswerable"]




def pick_questions(golden: list[dict], n: int) -> list[str]:
    """One question per type (diverse), in DEFAULT_TYPES order, then fill up in file order."""
    picked = []
    for t in DEFAULT_TYPES:
        q = next((g for g in golden if g["type"] == t and g["qid"] not in picked), None)
        if q:
            picked.append(q["qid"])
    picked += [g["qid"] for g in golden if g["qid"] not in picked]
    return picked[:n]




def flatten(responses: list[dict], scores: pd.DataFrame, golden: dict[str, dict], generator: str) -> pd.DataFrame:
    sc = scores.set_index(["qid", "pipeline"])
    rows = []
    for r in responses:
        g = golden[r["qid"]]
        m = sc.loc[(r["qid"], r["pipeline"])].to_dict()
        rows.append({
            "qid": r["qid"], "type": g["type"], "experiment": EXPERIMENTS[r["pipeline"]], "condition": r["pipeline"],
            "condition_label": f"{EXPERIMENTS[r['pipeline']]} {LABELS[r['pipeline']]}",
            "generator": generator, "answerable": g["answerable"],
            "question": g["question"], "reference_answer": g["reference_answer"],
            "evidence_doc_ids": ";".join(g["evidence_doc_ids"]),
            "retrieved_ids": ";".join(r["retrieved_ids"]),
            "retrieved_scores": ";".join(f"{c['score']:.4f}" for c in r["retrieved"]),
            "query_rewrites": " || ".join(r["extra"].get("rewrites", [])),
            "llm_answer": r["answer"], "refused": r["refused"], "finish_reason": r["finish_reason"],
            **{k: v for k, v in m.items() if k not in ("type", "answerable", "refused")},
        })
    return pd.DataFrame(rows)


def write_question_pages(out: Path, responses: list[dict], flat: pd.DataFrame, golden: dict, docs: dict,
                         conditions: list[str]) -> None:
    page_dir = out / "per_question"
    page_dir.mkdir(exist_ok=True)
    metric_cols = ["answer_correctness", "semantic_sim", "num_precision", "num_recall", "citation_validity",
                   "citation_support", "evidence_hit", "evidence_recall", "evidence_mrr", "correct",
                   "correct_refusal", "faithfulness", "grounded_faithfulness", "answer_relevancy",
                   "context_precision", "context_recall", "latency_total_ms", "tokens_total"]
    by_key = {(r["qid"], r["pipeline"]): r for r in responses}
    for qid in flat["qid"].unique():
        g = golden[qid]
        lines = [f"# {qid} - {g['type']}", "", f"**Question:** {g['question']}", "",
                 f"**Reference answer:** {g['reference_answer']}", "",
                 f"**Golden evidence:** {', '.join(g['evidence_doc_ids']) or '(none - unanswerable)'}", ""]
        for d in g["evidence_doc_ids"]:
            lines += [f"> {docs[d]['text'][:600]}{'...' if len(docs[d]['text']) > 600 else ''}", ""]
        for c in conditions:
            r = by_key.get((qid, c))
            if not r:
                continue
            row = flat[(flat.qid == qid) & (flat.condition == c)].iloc[0]
            lines += [f"## {LABELS[c]}", ""]
            if r["extra"].get("rewrites"):
                lines += ["**Query rewrites (GPT call role: query_rewrite):**", ""]
                lines += [f"- {q}" for q in r["extra"]["rewrites"]] + [""]
            if r["retrieved"]:
                lines += ["| rank | doc_id | score | golden evidence? |", "|---|---|---|---|"]
                lines += [f"| {c_['rank']} | {c_['doc_id']} | {c_['score']:.4f} | "
                          f"{'yes' if c_['doc_id'] in g['evidence_doc_ids'] else ''} |" for c_ in r["retrieved"]]
                lines.append("")
            else:
                lines += ["*(no retrieval)*", ""]
            lines += [f"**LLM answer** (refused={r['refused']}):", "", f"> {r['answer']}", ""]
            vals = [f"{k}={row[k]:.3f}" if isinstance(row.get(k), float) and pd.notna(row.get(k)) else
                    f"{k}={row[k]}" for k in metric_cols if k in row and pd.notna(row.get(k))]
            lines += ["**Metrics:** " + ", ".join(vals), ""]
        (page_dir / f"{qid}.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev", choices=["dev", "eval"])
    ap.add_argument("--n", type=int, default=5, help="number of questions (diverse pick)")
    ap.add_argument("--qids", nargs="*", help="explicit question IDs")
    ap.add_argument("--all-questions", action="store_true")
    ap.add_argument("--conditions", nargs="+", default=["naive", "hybrid", "multiquery", "baseline"],
                    choices=ALL_CONDITIONS)
    ap.add_argument("--generator", default="groq", choices=["groq", "gemini", "mock"])
    ap.add_argument("--ragas", action="store_true", help="also score with non-LLM RAGAS metrics + NLI faithfulness (no LLM judge)")
    ap.add_argument("--resume", help="run_id to resume")
    args = ap.parse_args()

    cfg = load_config()
    pre = preflight(cfg, args.split)
    golden_path = cfg["paths"]["golden_dir"] / f"golden_{args.split}.jsonl"
    golden_list = read_jsonl(golden_path)
    golden = {g["qid"]: g for g in golden_list}
    qids = [g["qid"] for g in golden_list] if args.all_questions else (args.qids or pick_questions(golden_list, args.n))

    run_id = args.resume or (f"{datetime.now():%Y%m%d-%H%M%S}-{args.split}-{len(qids)}q-"
                             f"{args.generator}-{config_hash(cfg)}")
    out = cfg["paths"]["results_dir"] / "exp1" / run_id
    meta = {"run_id": run_id, "experiment": "exp1_main_comparison", "split": args.split, "qids": qids,
            "conditions": args.conditions, "generator": args.generator,
            "generator_note": "STAND-IN generator for testing; thesis results use GPT-OSS 120B (groq)"
            if args.generator != "groq" else "GPT-OSS 120B via Groq",
            "config_hash": config_hash(cfg), "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **pre, "config": cfg}
    if not args.resume:
        write_json(meta, out / "run_meta.json")
    print(f"run {run_id}\nquestions: {qids}\nconditions: {args.conditions}\ngenerator: {args.generator}")

    gen = make_generator(args.generator, cfg)
    run(cfg, golden_path, out, gen, meta, conditions=args.conditions, qids=qids)

    responses = [r for r in read_jsonl(out / "responses.jsonl") if r["qid"] in set(qids)]
    docs = load_docs(cfg)
    scores, ragas_status = score_responses(responses, golden, cfg, ragas=args.ragas, conditions=args.conditions)
    meta["ragas_status"] = ragas_status
    scores.to_csv(out / "scores.csv", index=False)   # raw per-(qid, condition) scores -> scripts/08_statistics.py

    flat = flatten(responses, scores, golden, args.generator)
    order = {c: i for i, c in enumerate(args.conditions)}
    flat = flat.sort_values(["qid", "condition"], key=lambda s: s.map(order) if s.name == "condition" else s)
    flat.to_csv(out / "results.csv", index=False, encoding="utf-8-sig")
    summary = flat.groupby("condition_label").mean(numeric_only=True)
    keep = [c for c in ["correct", "answer_correctness", "num_precision", "num_recall", "citation_validity",
                        "citation_support", "evidence_hit", "evidence_recall", "refused", "faithfulness",
                        "grounded_faithfulness", "answer_relevancy", "context_precision", "context_recall",
                        "latency_retrieval_ms", "latency_expansion_ms", "latency_generation_ms",
                        "latency_total_ms", "tokens_total"] if c in summary]
    summary = summary[keep]
    summary.to_csv(out / "summary_by_condition.csv", encoding="utf-8-sig")
    write_question_pages(out, responses, flat, golden, docs, args.conditions)

    lines = [f"# Exp 1 run {run_id}", "", f"- split: {args.split}, questions: {', '.join(qids)}",
             f"- conditions: {', '.join(LABELS[c] for c in args.conditions)}",
             f"- generator: {meta['generator_note']}",
             f"- embedding: {cfg['embedding']['model']}, reranker: {cfg['reranker']['model']}, k={cfg['retrieval']['k']}",
             f"- RAGAS: {'yes (non-LLM metrics + NLI faithfulness, no LLM judge)' if args.ragas else 'no (deterministic metrics only)'}", "",
             "## Summary by condition (means)", "", summary.round(3).to_markdown(), "",
             "## Per question", ""]
    for qid in qids:
        g = golden[qid]
        lines.append(f"- [{qid}](per_question/{qid}.md) ({g['type']}): {g['question']}")
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    meta["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    write_json(meta, out / "run_meta.json")
    print(f"\nsaved results to {out}")
    with pd.option_context("display.width", 220, "display.max_columns", 30):
        print(summary.round(3))


if __name__ == "__main__":
    main()
