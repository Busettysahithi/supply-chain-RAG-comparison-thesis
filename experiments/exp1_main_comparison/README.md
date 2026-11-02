# Experiments 1-7: RAG architectures and the no-retrieval baseline

Each condition is reported as its own experiment. All seven share the same knowledge base, questions,
prompt, generator and evaluation, so they are directly comparable.

| Exp | Condition | Retrieval (only part that differs) |
|---|---|---|
| Exp 1 | RAG 1 – Naive | dense cosine top-5 (e5-base-v2, ChromaDB) |
| Exp 2 | RAG 2 – Hybrid | dense top-20 ‖ BM25 top-20 → Reciprocal Rank Fusion (c = 60) → top-5 |
| Exp 3 | RAG 3 – Multi-Query | GPT-OSS 120B writes 3 rewrites (`call_role=query_rewrite`) → dense top-5 per query → max-merge → top-5 |
| Exp 4 | RAG 4 – Reranking | dense top-20 → cross-encoder (ms-marco-MiniLM-L-6-v2) → top-5 |
| Exp 5 | Baseline | no retrieval |
| Exp 6 | RAG 5 – Corrective RAG (CRAG) | dense top-10 → GPT-OSS retrieval evaluator grades each doc relevant/partial/irrelevant (`call_role=retrieval_grade`) → if none relevant: GPT-OSS query rewrite + hybrid search for new docs, graded again → pass relevant (then partial) docs; if nothing usable, pass **no** documents so the model refuses |
| Exp 7 | RAG 6 – Hybrid + Reranking | dense top-20 ‖ BM25 top-20 → RRF → fused top-20 → cross-encoder → top-5 |

CRAG adaptation (Yan et al., 2024): the paper's web-search fallback is replaced by a corrective
search of the closed DataCo knowledge base (thesis scope), and strip-level knowledge refinement is
not needed because KB documents are short and self-contained. CRAG may pass fewer than k documents.

Shared and frozen across all conditions: knowledge base (100 docs), golden questions, prompt
(`configs/prompts/system_answer.txt`), generator (GPT-OSS 120B on Groq, temperature 0, seed 42), k = 5,
evaluation (no LLM judge: RAGAS 0.4.3 non-LLM metrics + NLI/number faithfulness). Pilot-selected settings live in `configs/frozen.yaml`.

## Run order (from the project root, with `.venv`)

```bash
# 0. one-time build (already done; each step verifies hashes of the previous one)
python scripts/01_prepare_data.py        # clean data, sample 50 orders, golden sources
python scripts/02_build_kb.py            # 100-doc knowledge base, every number verified
python scripts/03_build_indexes.py       # Chroma collections per embedding model
python scripts/04_build_golden.py        # 120 eval + 20 dev questions (Gemini, code-validated)
python scripts/05_pilot.py               # dev-set pilot -> configs/frozen.yaml

# 1. ONE question, step by step, all 7 experiments, with RAGAS
python experiments/exp1_main_comparison/run_one.py --qid D001

# 2. small end-to-end test (dev set, 5 diverse questions)
python experiments/exp1_main_comparison/run_exp1.py --n 5 --conditions naive hybrid multiquery rerank baseline crag hybrid_rerank --ragas

# 3. full run (120 eval questions x 7 experiments = 840 answers), then statistics
python experiments/exp1_main_comparison/run_exp1.py --split eval --all-questions \
    --conditions naive hybrid multiquery rerank baseline crag hybrid_rerank --generator groq --ragas
python scripts/08_statistics.py <run_id>
```

Every stage is resumable: `--resume <run_id>` skips answers already generated, and all LLM calls
(GPT-OSS answers and NLI scores) are cached on disk, so re-running never pays twice.

## Outputs

`results/exp1/single/<qid>-<time>/` — `trace.md` (every step, human-readable), `trace.json`, `results.csv`

`results/exp1/<run_id>/`
- `results.csv` — one row per (question, condition): question, reference answer, evidence, retrieved
  docs + scores, query rewrites, LLM answer, all metric values, latency, tokens
- `scores.csv` — raw scores (input to statistics) · `responses.jsonl` — full raw records incl. exact prompts
- `per_question/<qid>.md` — side-by-side view of all conditions · `summary_by_condition.csv` · `report.md`
- `stats/` — Friedman/Kendall's W, Wilcoxon+Holm, Cochran's Q, McNemar, RAG-vs-baseline, figures
