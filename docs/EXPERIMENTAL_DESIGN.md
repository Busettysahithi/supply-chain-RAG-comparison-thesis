# Experimental Design

This document is the formal design of the comparison experiment: variables, controls, units, hypotheses, procedure and analysis plan. It implements proposal §7.2 and §7.11–7.13, updated with decisions D1–D9 in [IMPLEMENTATION_PLAN.md §11](IMPLEMENTATION_PLAN.md#11-decisions-log--remaining-questions).
See also [END_TO_END_FLOW.md](END_TO_END_FLOW.md).

---

> **Design change (2026-10-04): no LLM-as-a-judge.** Evaluation uses only non-LLM metrics:
> RAGAS 0.4.3 non-LLM metrics (`IDBasedContextPrecision`, `IDBasedContextRecall`,
> `NonLLMContextPrecisionWithReference`, `NonLLMContextRecall`, `SemanticSimilarity`, `RougeScore`,
> `BleuScore`, `NonLLMStringSimilarity`) plus faithfulness computed with a fine-tuned NLI classifier
> (`cross-encoder/nli-deberta-v3-base`) on rule-split claims, with evidence-sentence selection and a
> deterministic number check. Gemini is used **only** to author the golden dataset. This supersedes
> D5 and every "Gemini judge" reference below. Generator: GPT-OSS 120B (unchanged).
> Conditions are reported as Exp 1-7 (Naive, Hybrid, Multi-Query, Reranking, Baseline, CRAG, Hybrid+Reranking).

## 1. Design type

**Within-subjects (repeated-measures) controlled comparison.**
- **Unit of analysis (block):** one evaluation question.
- **Treatment:** answering condition, with 5 levels: 4 RAG architectures plus a no-retrieval baseline.
- **Each question is answered under all 5 conditions**, so observations are paired. This allows the Friedman, Wilcoxon signed-rank, Cochran's Q and McNemar tests.

```
            Baseline   Naïve   Hybrid   Multi-Query   Reranking
Q001           x         x        x          x            x
Q002           x         x        x          x            x
 ...
Q120           x         x        x          x            x
```

Two analyses use these data:
- **Analysis A (primary; RQ1–RQ3):** compares the **4 RAG architectures** with each other, exactly as in the proposal.
- **Analysis B (secondary; retrieval effect):** compares **each RAG vs the no-retrieval baseline**, to show how much retrieval itself reduces hallucination and improves correctness.

## 2. Variables

### 2.1 Independent variable
| Variable | Levels | What differs between levels |
|---|---|---|
| Answering condition | Baseline (no retrieval), Naïve, Hybrid, Multi-Query, Reranking | **Only** the retrieval step: none / dense / dense+BM25+RRF / query expansion + dense / dense + cross-encoder |

### 2.2 Dependent variables

| Group | Metric | Scale | Computed on | Conditions | Analysis / RQ |
|---|---|---|---|---|---|
| Retrieval quality | Context precision (RAGAS) | 0–1 | answerable (96) | 4 RAG | A · RQ1 |
| | Context recall (RAGAS) | 0–1 | answerable | 4 RAG | A · RQ1 |
| | Evidence hit rate: ≥1 golden evidence doc retrieved *(judge-free)* | binary | answerable | 4 RAG | A · RQ1 |
| Answer quality | Answer relevancy (RAGAS) | 0–1 | answerable | all 5 | A, B · RQ1 |
| | Answer correctness (β = 0.5) | 0–1 | answerable | all 5 | A, B · RQ1/RQ2 |
| Faithfulness / hallucination | Faithfulness vs retrieved context (RAGAS) | 0–1 | answerable | 4 RAG | A · RQ1 |
| | Hallucination rate = 1 − faithfulness (per question) | 0–1 | answerable | 4 RAG | A · RQ2 |
| | **Evidence-grounded faithfulness** (claims checked against golden evidence docs) | 0–1 | answerable | all 5 | A, B · RQ2 |
| | Claim-level hallucination rate (pooled) | proportion | answerable | all 5 | descriptive |
| | Hallucinated (evidence-grounded faithfulness < 1) | binary | answerable | all 5 | A, B · RQ2 |
| Numbers | Numerical precision / recall | 0–1 | answerable questions with numbers in the reference | all 5 | A, B · RQ2 |
| Citations | Citation validity (cited ∈ retrieved) | 0–1 | answerable | 4 RAG | A · RQ2 |
| | Citation support (cited ∈ golden evidence) | 0–1 | answerable | 4 RAG | A · RQ2 |
| Refusal | Correct refusal | binary | unanswerable (24) | all 5 | A, B · RQ2 |
| | False refusal | binary | answerable (96) | all 5 | A, B · RQ2 |
| | Overall decision correct | binary | all 120 | all 5 | A, B · RQ2 |
| Correct overall | Correct (correctness ≥ 0.7 ∧ numeric precision = 1, or correct refusal) | binary | all 120 | all 5 | A, B · RQ2/RQ3 |
| Efficiency | Retrieval, expansion, rerank, generation and total latency (ms) | continuous | all 120 | all 5 | A · RQ3 (baseline descriptive) |
| | Prompt / completion / reasoning tokens, cost | count / $ | all 120 | all 5 | A · RQ3 |

**Why RAGAS context metrics are restricted to answerable questions and RAG conditions:** a correct refusal contains no claims, and the baseline has no retrieved context. Faithfulness and context precision/recall are undefined in those cases. Evidence-grounded faithfulness solves this for the baseline, and the refusal metrics cover the unanswerable questions.

**Expected baseline behaviour:** GPT-OSS 120B has no knowledge of DataCo's private figures. With the refusal instruction it should either refuse most answerable questions (high false-refusal rate) or invent numbers (high hallucination). Either result quantifies the value of retrieval.

### 2.3 Controlled variables (held identical across all levels)

| Control | Value (frozen after pilot) |
|---|---|
| Golden sources | `golden_source_full.csv` (180k) + `golden_source_orders.csv` (50 orders), fixed hashes |
| Knowledge base | **100 docs**: 50 order docs + 50 summary docs of ~200 words; 1 doc = 1 chunk |
| Embedding model | Pilot winner (bge-small / e5-base / MiniLM) |
| Vector store | Chroma, cosine |
| Final context size | **k = 5 chunks** in every RAG condition (0 for baseline) |
| Generator | Groq **`openai/gpt-oss-120b`**, temperature 0, fixed seed, max_tokens, reasoning_effort |
| System prompt and refusal string | Identical (baseline gets "No documents were retrieved." in place of context) |
| Evaluation questions | Frozen `golden_eval.jsonl`: 96 answerable + 24 unanswerable |
| Evaluator | No LLM judge: RAGAS 0.4.3 non-LLM metrics + NLI faithfulness (nli-deberta-v3-base), local embeddings |
| Metric thresholds (β = 0.5, correctness cut-off 0.7, number tolerance) | Fixed before the run |

### 2.4 Pipeline-specific parameters (part of the treatment, fixed before the run)
| Pipeline | Parameter | Value |
|---|---|---|
| Hybrid | dense N / BM25 N / RRF constant | 20 / 20 / 60 |
| Multi-Query | expansion model / number of rephrasings / per-query k / merge rule | GPT-OSS 120B / 3 / 5 / max cosine |
| Reranking | first-stage N / cross-encoder | 20 / pilot winner |

### 2.5 Known confounds and how they are handled
| Confound | Handling |
|---|---|
| Multi-Query uses extra LLM calls (cost/latency) | Reported in efficiency metrics. This is part of the treatment |
| Hybrid and Reranking see 20 candidates vs Naïve's 5 | Inherent to the architectures. Final context is equal (k = 5) |
| Baseline prompt is shorter (no context), so latency is lower | Expected. Baseline efficiency is descriptive only |
| API latency drift over time | Randomised condition order per question; all 5 conditions for a question run back-to-back |
| Gemini 3.7 Flash authored the references *and* judges | It never judges its own answers (the generator is GPT-OSS). Numbers are code-verified. Second-judge check on a subset (§8.5) |
| Pilot tuning leaking into evaluation | Separate dev set. Configuration frozen and git-tagged before the main run |
| Generator non-determinism | temperature 0 + seed. Optional 3-repeat stability check on 20 questions |
| Template-similar 200-word summaries confuse dense retrieval | Entity name in the title line and first sentence. This is a genuine property the pipelines are compared on |

## 3. Hypotheses

**Analysis A**, for each continuous metric *m* (Friedman, α = 0.05):
- **H0:** the distribution of *m* is the same across the 4 RAG architectures.
- **H1:** at least one differs.

Directional expectations, tested with two-sided pairwise Wilcoxon + Holm:

| ID | Expectation |
|---|---|
| H1a | Reranking > Naïve on **context precision** |
| H1b | Multi-Query > Naïve on **context recall** |
| H1c | Hybrid > Naïve on **direct factual / multi-condition** questions (exact terms such as order IDs, product names, cities). Exploratory subgroup analysis |
| H2a | Reranking has the lowest **hallucination rate** / highest faithfulness |
| H2b | Correct-refusal rates differ, with the largest difference on absent-*entity* unanswerable questions, where retrieval returns plausible near-misses |
| H3 | Naïve has the lowest total latency among the RAGs. Multi-Query has the highest latency and token use |

**Analysis B:**

| ID | Expectation |
|---|---|
| H4a | Every RAG > baseline on answer correctness and evidence-grounded faithfulness |
| H4b | Baseline has the highest false-refusal *or* hallucinated rate on answerable questions |

The directional statements guide interpretation only. All tests are two-sided.

## 4. Sample size and power

- **N = 120 questions** (96 answerable + 24 unanswerable) × 5 conditions = **600 responses**.
- Continuous metrics use N = 96 paired blocks. A Wilcoxon signed-rank test with n = 96 at α = 0.05/6 (worst-case Holm) has roughly 75–80% power for a moderate effect (r ≈ 0.3), and low power for small effects (r ≈ 0.1).
- **Refusal (n = 24 unanswerable):** with 24 pairs, McNemar can detect large differences (e.g. 20/24 vs 10/24 correct refusals), not subtle ones. Report exact binomial p-values with this caveat. This is better than the original 12.
- **Small-KB ceiling risk** (100 docs): all pipelines may often retrieve the right document. Report effect sizes with 95% bootstrap CIs so that null results remain informative.

## 5. Question set (stratification)

| Type | n | Primary metrics of interest |
|---|---|---|
| Direct factual | 13 | numerical accuracy, citation support |
| Comparative | 13 | context recall (needs ≥2 docs) |
| Category-level | 11 | context precision |
| Geographic | 11 | context precision |
| Profit-related | 11 | numerical accuracy |
| Risk explanation | 13 | faithfulness, hallucination |
| Multi-condition | 13 | context recall, Hybrid vs Naïve |
| Trend | 11 | context recall |
| Unanswerable: absent attribute | 12 | correct refusal |
| Unanswerable: absent entity / out of range | 12 | correct refusal (hard case) |
| **Total** | **120** | |

Question type is recorded on every row. Results are also broken down by type, descriptively (exploratory).

## 6. Procedure

1. **Freeze**: golden sources, KB, indexes, golden eval set, config. Verify all hashes.
2. **Warm-up**: load the embedding and cross-encoder models. Send one discarded Groq call to exclude cold-start latency.
3. **Execution order**: for each question (in a seeded random order), run the 5 conditions in a seeded random permutation. Log everything.
4. **Failure handling**: retry API errors up to 5 times with backoff. A question that still fails is re-run later. If it cannot complete for *all* conditions, it is excluded from paired tests for every condition (listwise deletion), and the exclusion is reported.
5. **Judging**: RAGAS with the cached Gemini 3.7 Flash judge. The judge sees only (question, contexts, answer, reference). Condition names are **blinded** (rows shuffled, no condition label in the prompt).
6. **Custom metrics**: deterministic code, apart from the local-embedding semantic similarity in answer correctness.
7. **Analysis**: Section 8, run once on the frozen scores. The analysis script is written and tested on pilot data **before** the main run.

## 7. Operational definitions (fixed before the run)

| Term | Definition |
|---|---|
| Refused | The answer contains the fixed refusal sentence (case-insensitive), or a fuzzy match ≥ 0.85, or matches a small list of refusal patterns ("cannot answer", "not enough information" without any cited doc ID) |
| Number match | Same value after rounding to the reference's precision. Percentages in percentage points. Tolerance ±0.05 for rates, ±0.01 for money |
| Numbers excluded from extraction | Doc IDs, order IDs, numbers present verbatim in the question, list enumerators |
| Citation | Regex `\[([A-Z]+-[A-Za-z0-9\-#]+)\]` |
| Hallucinated (binary) | Evidence-grounded faithfulness < 1.0 (at least one claim not supported by the golden evidence) |
| Correct (binary) | Answerable: correctness ≥ 0.7 and numerical precision = 1 (or the answer has no numbers when the reference has none). Unanswerable: refused |

## 8. Statistical analysis plan

```mermaid
flowchart TD
    S[(scores.parquet)] --> D[Descriptives: mean, SD, median, IQR<br/>box/violin per metric × condition]
    D --> SW[Shapiro–Wilk per metric × condition<br/>reported, not used for test choice]
    SW --> AA[Analysis A: 4 RAGs]
    SW --> AB[Analysis B: each RAG vs baseline]
    AA --> C{metric type}
    C -->|continuous| F[Friedman χ²F, df = 3<br/>+ Kendall's W]
    F -->|p < .05| W[6 × Wilcoxon signed-rank<br/>zero_method = pratt, Holm]
    W --> ES1[rank-biserial r + 95% bootstrap CI]
    F -->|p ≥ .05| NS[Report no difference + W + CIs]
    C -->|binary| CQ[Cochran's Q, df = 3]
    CQ -->|p < .05| MN[6 × McNemar<br/>exact if b + c < 25, Holm]
    MN --> ES2[Odds ratio b/c + Cohen's g]
    AB --> B1[4 × Wilcoxon or McNemar per metric<br/>Holm across the 4]
```

### 8.1 Continuous metrics (Analysis A)
- **Friedman test:** χ²F = 12N / (k(k+1)) · Σ (R̄ⱼ − (k+1)/2)², with k = 4 and df = 3.
- **Kendall's W** = χ²F / (N(k − 1)). Read as 0.1 small, 0.3 moderate, 0.5 large.
- **Post-hoc**, only if the Friedman p < .05: Wilcoxon signed-rank for the 6 pairs, with `zero_method="pratt"` (ties are common with bounded scores) and Holm across the 6.
- **Effect size:** matched-pairs rank-biserial r = (W⁺ − W⁻) / (W⁺ + W⁻). Read |r| as 0.1 small, 0.3 medium, 0.5 large.

### 8.2 Binary metrics (Analysis A)
- **Omnibus:** Cochran's Q (`statsmodels.stats.contingency_tables.cochrans_q`).
- **Pairwise:** McNemar. χ² = (b − c)² / (b + c), or the exact binomial test when b + c < 25. Holm across the 6 pairs.
- **Effect sizes:** OR = b / c (Haldane +0.5 if b or c = 0); Cohen's g = |b/(b+c) − 0.5|, read as 0.05 small, 0.15 medium, 0.25 large.
- **Outcomes tested:** Correct, Hallucinated, Overall decision correct, Correct refusal (n = 24).

### 8.3 Analysis B: retrieval effect
- For each metric defined for the baseline (answer correctness, answer relevancy, evidence-grounded faithfulness, numerical accuracy, refusal, correct): compare each of the 4 RAGs vs the baseline.
  - Continuous metrics: Wilcoxon.
  - Binary metrics: McNemar.
  - Holm across the 4 comparisons per metric, with the same effect sizes as above.
- This is kept separate from Analysis A so the proposal's RQ1–RQ3 4-way comparison is unchanged.

### 8.4 Efficiency
Latency and token metrics for the 4 RAGs go through Friedman → Wilcoxon (as in 8.1). Means ± SD and medians are reported for all 5 conditions.

### 8.5 Multiplicity policy and robustness
- Holm is applied within each metric family (6 pairs in A, 4 comparisons in B). Metrics address distinct questions and are not jointly corrected, and the thesis states this.
- **Primary endpoints (pre-declared):** faithfulness, context precision, context recall, answer correctness, Correct (binary). Everything else is secondary or exploratory.
- **Second-judge check:** re-score 30 random answerable questions × 4 RAGs with a judge from a different family (e.g. a non-GPT-OSS model on Groq, or Gemini 3.6 Flash as named in the proposal). Report agreement (Spearman ρ; Cohen's κ for binaries). This addresses the concern that Gemini both authored and judged.
- Exclude the risk-explanation questions (the most subjective type) and confirm the conclusions hold.
- Optional: run-to-run stability on 20 questions × 3 repeats.

## 9. Reporting template (thesis Chapter 5)

1. KB and golden set statistics: doc counts by type, summary word-count distribution, question distribution, validation drops.
2. Table: per metric × condition, mean ± SD and median [IQR].
3. Table: Friedman χ², p, Kendall's W per metric (Analysis A).
4. Table: pairwise Wilcoxon (Holm p, r [95% CI]).
5. Table: Cochran's Q / McNemar for the binary outcomes, with OR and g.
6. Table: RAG vs baseline (Analysis B).
7. Figures: violin plots for primary metrics, rank plot, latency/cost bars, refusal confusion matrix per condition.
8. Per-question-type breakdown (exploratory).
9. Error analysis: 3–5 qualitative examples per condition (hallucination, wrong number, wrong refusal).
10. Threats to validity.

## 10. Threats to validity

| Type | Threat | Mitigation |
|---|---|---|
| Internal | Configuration tuned on the test questions | Separate dev set, frozen config |
| Internal | Judge bias (LLM-as-judge; Gemini authored the references) | Temperature 0, blinded, second-judge subset, code-verified numbers |
| Construct | RAGAS faithfulness ≠ factual truth | Paired with code-based numerical and citation checks against the golden sources |
| Construct | "Risk explanation" is descriptive, not causal | Prompt forbids causal claims. Scope table §6 |
| External | 100-doc KB (50 order + 50 summary), one dataset, one generator | Stated as scope |
| Statistical | Moderate power (N = 96 / 24) | Effect sizes + CIs. Null results are reported as such |
