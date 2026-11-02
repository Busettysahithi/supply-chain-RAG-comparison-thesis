"""Exp 1 - step-by-step end-to-end run of ONE question through every condition, with RAGAS.

Shows and saves every stage so the whole pipeline can be inspected:
  Step 1  pre-flight: artefact hashes, frozen config, models
  Step 2  the question, its reference answer and golden evidence
  Step 3  retrieval internals per condition
            RAG 1 Naive        dense cosine top-k
            RAG 2 Hybrid       dense top-N | BM25 top-N -> Reciprocal Rank Fusion -> top-k
            RAG 3 Multi-Query  GPT-OSS rewrites (call_role=query_rewrite) -> dense per query -> max-merge
            RAG 4 Reranking    dense top-N -> cross-encoder scores -> top-k
            Baseline           no retrieval
  Step 4  the exact prompt sent to GPT-OSS 120B and its answer (call_role=answer_generation)
  Step 5  deterministic metrics (correctness, numbers, citations, evidence, refusal, latency, tokens)
  Step 6  non-LLM RAGAS metrics (ID-based context precision/recall, semantic similarity, ROUGE-L, BLEU)
          + NLI/number-based faithfulness (no LLM judge)
  Step 7  comparison table + saved artefacts

Usage
  python experiments/exp1_main_comparison/run_one.py --qid D001
  python experiments/exp1_main_comparison/run_one.py --qid Q017 --split eval --no-ragas

Output: results/exp1/single/<qid>-<timestamp>/  trace.md, trace.json, results.csv
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from ragrisk.config import config_hash, load_config  # noqa: E402
from ragrisk.experiment import ALL_CONDITIONS, EXPERIMENTS, LABELS, make_generator, preflight, score_responses  # noqa: E402
from ragrisk.io_utils import read_jsonl, write_json  # noqa: E402
from ragrisk.rag.factory import build_pipelines  # noqa: E402
from ragrisk.rag.resources import Resources  # noqa: E402

SHOW = ["correct", "answer_correctness", "num_precision", "num_recall", "citation_support",
        "faithfulness", "grounded_faithfulness", "numeric_grounding", "answer_relevancy",
        "context_precision", "context_recall", "context_precision_text", "context_recall_text",
        "semantic_similarity", "rouge_l", "bleu", "string_similarity",
        "refused", "latency_total_ms", "tokens_total"]


class Trace:
    """Prints each step and collects it for trace.md."""

    def __init__(self):
        self.md: list[str] = []

    def h(self, text: str):
        print(f"\n{'=' * 100}\n{text}\n{'=' * 100}")
        self.md += ["", f"## {text}", ""]

    def sub(self, text: str):
        print(f"\n--- {text}")
        self.md += ["", f"### {text}", ""]

    def line(self, text: str = ""):
        print(text)
        self.md.append(text)

    def table(self, df: pd.DataFrame):
        print(df.to_string())
        self.md += [df.to_markdown(), ""]


def retrieval_detail(name: str, row: dict, res: Resources, question: str, evidence: list[str], t: Trace):
    """Explain how the condition built its top-k (beyond the final list)."""
    ex = row["extra"]
    if name == "hybrid":
        t.line(f"dense top-5 : {ex['dense_top']}")
        t.line(f"BM25  top-5 : {ex['bm25_top']}")
        t.line("fused with RRF, score = sum 1/(60 + rank)")
    elif name == "multiquery":
        t.line("GPT-OSS query rewrites (separate call, call_role=query_rewrite):")
        for i, q in enumerate(ex.get("rewrites", []), 1):
            t.line(f"  {i}. {q}")
        t.line("each query -> dense top-5; merged by max cosine score")
    elif name == "rerank":
        t.line(f"first-stage dense top-5 (of 20 candidates): {ex['first_stage_top']}")
        t.line("re-scored by cross-encoder; final order below is by cross-encoder score")
    elif name == "hybrid_rerank":
        t.line(f"dense top-5 : {ex['dense_top']}")
        t.line(f"BM25  top-5 : {ex['bm25_top']}")
        t.line(f"RRF-fused top-5 (of 20 fused candidates sent to the cross-encoder): {ex['fused_top']}")
        t.line("re-scored by cross-encoder; final order below is by cross-encoder score")
    elif name == "crag":
        for rnd in ex["crag_rounds"]:
            label = "dense retrieval" if rnd["round"] == 1 else "corrective retrieval (rewritten query, hybrid)"
            t.line(f"round {rnd['round']} - {label}; query: {rnd['query']}")
            t.line(f"  retrieval evaluator (GPT-OSS, call_role=retrieval_grade, parse_ok={rnd['parse_ok']}):")
            for d, gr in rnd["grades"].items():
                t.line(f"    {d:<28} {gr}{'   <- golden evidence' if d in evidence else ''}")
        t.line(f"CRAG action: {ex['crag_action'].upper()}  (relevant={ex['n_relevant']}, partial={ex['n_partial']})")
        if ex["crag_action"] == "incorrect":
            t.line("no usable evidence -> no documents passed to the generator (expected: refusal)")
    if row["retrieved"]:
        df = pd.DataFrame([{"rank": c["rank"], "doc_id": c["doc_id"], "score": round(c["score"], 4),
                            "golden evidence": "YES" if c["doc_id"] in evidence else ""} for c in row["retrieved"]])
        t.table(df.set_index("rank"))
    else:
        t.line("(no retrieval - the model only sees 'No documents were retrieved.')")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qid", default="D001")
    ap.add_argument("--split", default="dev", choices=["dev", "eval"])
    ap.add_argument("--conditions", nargs="+", default=ALL_CONDITIONS, choices=ALL_CONDITIONS)
    ap.add_argument("--generator", default="groq", choices=["groq", "gemini", "mock"])
    ap.add_argument("--no-ragas", action="store_true")
    args = ap.parse_args()
    t = Trace()
    t.md.append(f"# Exp 1 single-question trace: {args.qid}")

    # ---------------------------------------------------------------- Step 1
    t.h("Step 1 - Pre-flight checks and frozen configuration")
    cfg = load_config()
    pre = preflight(cfg, args.split)
    for k, v in pre["checks"].items():
        t.line(f"[{'OK' if v else 'FAIL'}] {k}")
    t.line(f"embedding={cfg['embedding']['model']}  reranker={cfg['reranker']['model']}  k={cfg['retrieval']['k']}  "
           f"generator={cfg['generator']['model']} ({args.generator})  faithfulness-NLI={cfg['evaluation']['nli_model']}  "
           f"config_hash={config_hash(cfg)}")

    # ---------------------------------------------------------------- Step 2
    t.h("Step 2 - Question, reference answer and golden evidence")
    golden = {g["qid"]: g for g in read_jsonl(cfg["paths"]["golden_dir"] / f"golden_{args.split}.jsonl")}
    if args.qid not in golden:
        raise SystemExit(f"{args.qid} not in golden_{args.split}.jsonl")
    g = golden[args.qid]
    res = Resources(cfg)
    t.line(f"qid={g['qid']}  type={g['type']}  answerable={g['answerable']}")
    t.line(f"QUESTION : {g['question']}")
    t.line(f"REFERENCE: {g['reference_answer']}")
    t.line(f"EVIDENCE : {g['evidence_doc_ids'] or '(none - the correct behaviour is to refuse)'}")
    for d in g["evidence_doc_ids"]:
        t.line(f"> {res.text(d)}")

    # ---------------------------------------------------------------- Steps 3-4
    gen = make_generator(args.generator, cfg)
    pipes = build_pipelines(cfg, gen, res, args.conditions)
    res.dense("warm-up", 1)
    if "rerank" in pipes:
        res.reranker.score("warm-up", ["warm-up"])
    responses = []
    for name, p in pipes.items():
        t.h(f"Steps 3-4 - {EXPERIMENTS[name]}: {LABELS[name]}")
        t0 = time.perf_counter()
        row = p.answer(g["question"])
        row.update({"qid": g["qid"], "type": g["type"], "answerable": g["answerable"],
                    "wall_ms": round((time.perf_counter() - t0) * 1000, 1)})
        responses.append(row)
        t.sub("Step 3 - Retrieval")
        retrieval_detail(name, row, res, g["question"], g["evidence_doc_ids"], t)
        t.sub("Step 4 - Prompt sent to the generator (user message, truncated) and answer")
        user = row["prompt_messages"][-1]["content"]
        t.line(f"{user[:700]} ...[{len(user)} chars total]" if len(user) > 700 else user)
        t.line("")
        t.line(f"ANSWER (refused={row['refused']}, finish={row['finish_reason']}):")
        t.line(f"> {row['answer']}")
        tm, tk = row["timing_ms"], row["tokens"]
        t.line(f"latency ms: retrieval={tm['retrieval']:.0f} expansion={tm['expansion']:.0f} "
               f"rerank={tm['rerank']:.0f} grading={tm['grading']:.0f} generation={tm['generation']:.0f} "
               f"total={tm['total']:.0f}")
        t.line(f"tokens: answer prompt={tk['answer_prompt']} completion={tk['answer_completion']} "
               f"reasoning={tk['answer_reasoning']} | rewrite prompt={tk['rewrite_prompt']} "
               f"completion={tk['rewrite_completion']} | grade prompt={tk['grade_prompt']} "
               f"completion={tk['grade_completion']}")

    # ---------------------------------------------------------------- Steps 5-6
    t.h("Steps 5-6 - Deterministic metrics + non-LLM RAGAS metrics (no LLM judge)")
    scores, status = score_responses(responses, golden, cfg, ragas=not args.no_ragas, conditions=args.conditions)
    if status.get("ragas"):
        t.line(f"evaluator: {status['evaluator']}")
        t.line(f"NLI model: {status['nli_model']} (entailment >= {status['entailment_threshold']} "
               f"AND numbers present in the premise)  complete={status['complete']}")
    else:
        t.line("RAGAS skipped (--no-ragas)")

    # ---------------------------------------------------------------- Step 7
    t.h("Step 7 - Comparison across conditions")
    sc = scores.set_index("pipeline").reindex(args.conditions)
    sc.index = [f"{EXPERIMENTS[c]} {LABELS[c]}" for c in sc.index]
    t.table(sc[[c for c in SHOW if c in sc.columns]].T.round(3))

    out = cfg["paths"]["results_dir"] / "exp1" / "single" / f"{args.qid}-{datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    results = scores.merge(pd.DataFrame([{"pipeline": r["pipeline"], "question": g["question"],
                                          "reference_answer": g["reference_answer"],
                                          "retrieved_ids": ";".join(r["retrieved_ids"]),
                                          "query_rewrites": " || ".join(r["extra"].get("rewrites", [])),
                                          "llm_answer": r["answer"]} for r in responses]), on="pipeline")
    results.to_csv(out / "results.csv", index=False, encoding="utf-8-sig")
    write_json({"qid": args.qid, "split": args.split, "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "config_hash": config_hash(cfg), "preflight": pre, "ragas_status": status, "golden": g,
                "responses": responses, "scores": json.loads(scores.to_json(orient="records"))}, out / "trace.json")
    (out / "trace.md").write_text("\n".join(t.md), encoding="utf-8")
    print(f"\nsaved: {out}")


if __name__ == "__main__":
    main()
