# Implementation Plan

**Project:** RAGAS-Based Statistical Evaluation of Hallucination-Aware RAG for Explainable Supply Chain Delivery Risk Analysis
**Source:** Research Proposal v10 (Busetty Sahithi, LJMU MSc AI/ML)
**Companion docs:** [END_TO_END_FLOW.md](END_TO_END_FLOW.md) · [EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md)

This plan turns the proposal's methodology (Section 7) into buildable work packages. It also covers the scope decisions given after the proposal (see [Section 11](#11-decisions-log--remaining-questions)):

> **Design change (2026-10-04): no LLM-as-a-judge.** Evaluation uses only non-LLM metrics:
> RAGAS 0.4.3 non-LLM metrics (`IDBasedContextPrecision`, `IDBasedContextRecall`,
> `NonLLMContextPrecisionWithReference`, `NonLLMContextRecall`, `SemanticSimilarity`, `RougeScore`,
> `BleuScore`, `NonLLMStringSimilarity`) plus faithfulness computed with a fine-tuned NLI classifier
> (`cross-encoder/nli-deberta-v3-base`) on rule-split claims, with evidence-sentence selection and a
> deterministic number check. Gemini is used **only** to author the golden dataset. This supersedes
> D5 and every "Gemini judge" reference below. Generator: GPT-OSS 120B (unchanged).
> Conditions are reported as Exp 1-7 (Naive, Hybrid, Multi-Query, Reranking, Baseline, CRAG, Hybrid+Reranking).

| # | Decision |
|---|---|
| D1 | Knowledge base = **exactly 100 documents in total**: **50 order-level documents** (50 sampled orders) + **50 summary documents computed from the full 180k cleaned dataset** |
| D2 | Each summary document is **~200 words** (validated 180–220) |
| D3 | **`Order Id` is kept** (in text and metadata). All customer IDs and PII are dropped |
| D4 | Golden (evaluation) dataset authored by **Gemini 3.7 Flash**. Every number is code-verified against pandas |
| D5 | ~~RAGAS judge = Gemini~~ → **superseded: no LLM judge** (non-LLM RAGAS metrics + NLI faithfulness) |
| D6 | Answer generator = **Groq `openai/gpt-oss-120b`** only (no 20B) |
| D7 | A 5th condition is added: **no-retrieval LLM baseline** (same 120B model, no context) |
| D8 | **24 unanswerable** questions in a total of 120 (96 answerable) |
| D9 | All **four RAG pipelines** implemented: Naïve, Hybrid, Multi-Query, Reranking |

Anything marked **[DECISION NEEDED]** is still open and listed in Section 11.

---

## 1. Facts verified from the actual dataset

The proposal describes the data at a high level. I profiled `Dataco Dataset/DataCoSupplyChainDataset.csv` directly. Several findings change the implementation:

| Check | Proposal says | Actual data | Impact |
|---|---|---|---|
| Shape | ~180,000 rows × 52 attributes | **180,519 rows × 53 columns** | Update Section 6 / 7.3 text |
| Encoding | – | **ISO-8859-1 (latin-1)**. A default UTF-8 read fails | Loader must pass `encoding="latin-1"` |
| Row grain | "records" / "orders" | Each row is an **order item**. 65,752 unique `Order Id`s, 1–5 items per order | Order-level docs must group by `Order Id`, or be item-level docs (see 11.1) |
| `Product Status` | always 0 | Confirmed: always 0 | Drop ✔ |
| `Product Description` | always empty | Confirmed: 100% null | Drop ✔ |
| `Order Zipcode` | not mentioned | **86% missing** | Drop (add to Table 7.3) |
| `Benefit per order` vs `Order Profit Per Order` | both kept | **Identical in every row** | Keep one (`Order Profit Per Order`) |
| `Sales per customer` vs `Order Item Total` | Order Item Total listed as both kept (T7.2) and excluded (T7.3) | **Identical in every row**. This is the net, post-discount amount | Keep `Order Item Total` (net revenue), drop `Sales per customer` |
| `Sales` | kept | = `Order Item Product Price × Quantity` (gross, pre-discount) | Keep. Label it "gross sales" in the text |
| `Product Price` vs `Order Item Product Price` | Product Price dropped | Identical | Drop ✔ |
| `Late_delivery_risk` | target-like risk flag | **Deterministic**: 1 ⇔ `Delivery Status = "Late delivery"` | Treat as a label, not a "factor". Explanations must not present it as independent evidence |
| `Days for shipment (scheduled)` | numeric | **Fixed by shipping mode**: Same Day = 0, First = 1, Second = 2, Standard = 4 | Useful for explanations. Questions must not treat it as variable |
| `Customer Country/State/City` | "customer geography" | Per the description file, the **store location**. Only `EE. UU.` and `Puerto Rico` appear | Standardise `EE. UU.` → `United States`. Use `Order *` fields + `Market` for delivery geography |
| `Latitude/Longitude` | warehouse | Store location | Drop ✔ |
| `Customer Email/Password` | PII | Already masked (`XXXXXXXXX`) | Drop anyway ✔ |
| `Product Image`, `Order Item Profit Ratio` | not mentioned | URL / ratio | Drop image URL. **Keep** profit ratio (useful for profitability questions) |
| Date range | – | 2015-01-01 → 2018-01-31 | Temporal summaries span ~3 years |
| Late-delivery rate (full data) | – | 54.8%. By mode: First 95.3%, Second 76.6%, Same Day 45.7%, Standard 38.1% | Shows strong shipping-mode patterns, so good material for the explanation questions |
| Cardinality | – | 50 categories, 11 departments, 118 products, 164 order countries, 23 regions, 5 markets | Summaries are computed on the full dataset (D1), so every category and region has meaningful n |

Found during the build (WP1/WP2):

| Finding | Handling in code |
|---|---|
| `Order Country` is stored **in Spanish** for all 164 countries ("Alemania", "Estados Unidos") | Translated to English via a complete mapping (`data/country_names.py`); the build fails on any unmapped value. State and city names are local proper nouns and are left unchanged |
| `Order Region` has stray spaces ("South of  USA  ") | Whitespace normalised on all text columns |
| Order-level fields (dates, mode, status, destination, segment, payment) are constant within an order; `Order Profit Per Order` and `Order Item Total` are **not** | The profit column is renamed `order_item_profit`. Order docs list per-item and total figures |
| Raw money and ratio values carry float32 artefacts (314.6400146) | Rounded to 2 dp in the golden source |
| `Advance shipping` occurs only with Standard Class | The sample covers all 12 non-empty status × mode strata |
| Some product names are truncated in the raw data ("…Comfort Bi"), and some products sit in unexpected categories | Kept as-is: the KB must match the data |

`tokenized_access_logs.csv` (web click-stream) is **not used**. The proposal's scope is the supply chain CSV only.

---

## 2. Technology stack (pinned)

| Concern | Choice | Notes |
|---|---|---|
| Language | Python 3.12 (3.12.4 installed locally) | |
| Data | pandas 2.2, numpy | |
| Embeddings | `sentence-transformers`. Pilot: `all-MiniLM-L6-v2`, `BAAI/bge-small-en-v1.5`, `intfloat/e5-base-v2` | e5 needs `query: ` / `passage: ` prefixes. bge needs its query instruction. **All-MiniLM truncates input at 256 word-pieces**, and a 200-word summary is ~260–300 word-pieces, so its tail would be silently dropped. bge-small and e5-base accept 512, so prefer them |
| Vector store | **ChromaDB** (persistent, cosine space) | Recommended over FAISS: persistence, metadata and a small corpus. FAISS can be kept as the pilot comparison only |
| Sparse retrieval | `rank-bm25` (BM25Okapi) | Same chunk set as Chroma |
| Reranker | Cross-encoder `cross-encoder/ms-marco-MiniLM-L-6-v2` (pilot vs `BAAI/bge-reranker-base`) | **[DECISION NEEDED]**: the proposal does not name a reranker |
| Generator | Groq **`openai/gpt-oss-120b`** (D6) | Same model, prompt, temperature, max tokens and k for all 4 pipelines and the baseline |
| Query expansion (Multi-Query) | Same Groq 120B model | Per proposal Fig 7.4. See 11 for confirmation |
| Golden dataset author | **Gemini 3.7 Flash** (`google-genai` SDK) | Confirm the exact model ID string in Google AI Studio |
| RAGAS judge LLM | **Gemini 3.7 Flash** (D5), temperature 0 | A different model family from the generator, so the judge never grades its own answers |
| RAGAS embeddings | Same local sentence-transformer as retrieval | Used by answer relevancy and the semantic part of answer correctness. No extra API |
| RAG orchestration | Plain Python modules (thin), LangChain only where useful | Avoid hiding retrieval logic inside framework abstractions, since the pipelines *are* the independent variable |
| Evaluation | `ragas` 0.4.x | |
| Statistics | scipy, statsmodels, pingouin (optional) | |
| Config | YAML + `.env` (`GROQ_API_KEY`, `GEMINI_API_KEY`) | Keys are never committed |
| Tracking | Git + JSONL run logs + config hash per run | Section 7.13 reproducibility |

---

## 3. Repository layout

```
Sahithi/
├── Dataco Dataset/                 # raw data (read-only, never modified)
├── docs/                           # this plan, flow, experimental design
├── configs/
│   ├── experiment.yaml             # all controlled variables in one place
│   └── prompts/
│       ├── system_answer.txt       # generator system prompt (shared by all 4)
│       ├── multiquery_expand.txt
│       └── golden_gemini.txt
├── src/ragrisk/
│   ├── config.py                   # loads YAML + .env, exposes frozen settings
│   ├── data/
│   │   ├── load.py                 # latin-1 load, column rename to snake_case
│   │   ├── clean.py                # Table 7.3 drops + Table 7.4 steps
│   │   └── sample.py               # reproducible 100-order selection
│   ├── kb/
│   │   ├── textualize.py           # order-level docs
│   │   ├── summaries.py            # 6 aggregate doc types (Table 7.5)
│   │   ├── verify.py               # programmatic fact check of every doc
│   │   └── chunk.py                # 1 doc = 1 chunk; recursive split if long
│   ├── index/
│   │   ├── embed.py
│   │   ├── vector_store.py         # Chroma build/load
│   │   └── bm25_index.py
│   ├── rag/
│   │   ├── base.py                 # RAGPipeline interface + timing/token capture
│   │   ├── naive.py
│   │   ├── hybrid.py
│   │   ├── multiquery.py
│   │   ├── rerank.py
│   │   ├── baseline.py             # no-retrieval LLM baseline (D7)
│   │   ├── generator.py            # Groq client, retries, usage capture
│   │   └── prompt.py               # context formatting with [DOC-ID] tags
│   ├── golden/
│   │   ├── facts.py                # pandas fact sheets per question type
│   │   ├── generate.py             # Gemini 3.7 Flash question/answer authoring
│   │   ├── validate.py             # numeric + evidence + unanswerable checks
│   │   └── freeze.py               # write read-only golden_eval.jsonl + hash
│   ├── eval/
│   │   ├── run_pipelines.py        # 4 pipelines × N questions → responses.jsonl
│   │   ├── ragas_eval.py
│   │   ├── custom_metrics.py       # correctness, numeric acc., citation acc., refusal
│   │   └── efficiency.py
│   └── stats/
│       ├── tests.py                # Shapiro, Friedman, Wilcoxon+Holm, McNemar
│       ├── effect_sizes.py         # Kendall's W, rank-biserial, OR, Cohen's g
│       └── report.py               # tables + figures
├── scripts/                        # numbered, one per stage (see Section 4)
├── data/                           # generated (git-ignored except small artefacts)
│   ├── interim/cleaned_full.parquet
│   ├── golden_source/golden_source_full.csv    # full cleaned 180k rows, read-only (summaries)
│   ├── golden_source/golden_source_orders.csv  # item rows of the 50 sampled orders, read-only
│   ├── kb/documents.jsonl
│   ├── vectorstore/                          # Chroma persist dir
│   ├── golden/pilot_dev.jsonl                # pilot questions (NOT used in final)
│   └── golden/golden_eval.jsonl              # frozen, read-only, hashed
├── results/runs/<run_id>/          # responses, scores, stats, figures, config snapshot
├── notebooks/                      # EDA + result exploration only (no core logic)
├── tests/                          # unit tests for cleaning, textualisation, metrics, stats
├── requirements.txt
└── .env.example
```

---

## 4. Work packages

Each package lists its inputs, outputs, a definition of done (DoD), and the proposal section it implements.

### WP0. Project setup *(Gantt: Library installation and System setup)*
- Create the venv, `requirements.txt` with pinned versions, `.env.example`, `configs/experiment.yaml`, and `git init`.
- Smoke-test API keys: one Groq call and one Gemini call.
- **DoD:** `python scripts/00_smoke_test.py` passes.

### WP1. Data loading, cleaning, golden source *(§7.3–7.5, Objective 1)*
1. `load.py`: read with `encoding="latin-1"`. Strip header whitespace (headers contain trailing spaces, e.g. `"Days for shipping (real)     "`). Rename to snake_case.
2. `clean.py`:
   - Drop the Table 7.3 fields, plus `Order Zipcode`, `Product Image`, `Sales per customer` and `Benefit per order` (see Section 1). Keep `Order Id` **(see 11.3)**.
   - Exact-duplicate removal (currently 0 duplicates; log the count anyway).
   - Missing values: none remain in kept columns after the drops. Implement the proposal rule anyway (numeric → `"data not available"` only at text-render time, not in the numeric column; categorical → `"Unknown"`).
   - Dates → `datetime64` (format `%m/%d/%Y %H:%M`). Derive `order_year`, `order_month`, `order_quarter` and `shipping_delay_days = real − scheduled`.
   - Categorical standardisation: trim, normalise case, map `EE. UU.` → `United States`. Keep accented city names (latin-1 decoded correctly).
   - Numeric validation: type checks, `sales ≈ price × qty` assertion (tolerance 1e-3), and the `late_delivery_risk ⇔ delivery_status` assertion.
3. `sample.py` selects **50 orders** (D1). Each order includes all of its 1–5 item rows, giving ~140 rows.
   - Stratify by `delivery_status × shipping_mode` (proportional, with at least 2 orders per non-empty stratum) so late, advance, on-time and cancelled, and all four modes, are represented.
   - Prefer spreading across markets.
   - Fixed `random_state` (from config).
4. Save **two** golden source files, both read-only (`os.chmod(..., stat.S_IREAD)`), with SHA-256s in `data/golden_source/MANIFEST.json`:
   - `golden_source_full.csv`: full cleaned dataset (180,519 rows). The source for all summary docs and summary questions.
   - `golden_source_orders.csv`: item rows of the 50 sampled orders. The source for order docs and order-level questions.
- **DoD:** unit tests pass. The manifest lists row counts, column list, hashes, seed and the sampled order IDs.

### WP2. Textualisation and knowledge base *(§7.6, Table 7.5)*
- **Order-level documents (50).** One per sampled order, listing every item in the order, from a fixed template. Example (single-item order):
  > `[ORD-77202]` Order 77202 was placed on 31 Jan 2018 (Consumer segment, DEBIT payment) for 1 × Smart watch (Fitness department, Sporting Goods category) at 327.75 with a 4% discount (13.11), net total 314.64 and profit 91.25 (profit ratio 0.29). It was shipped by Standard Class to Bekasi, Java Occidental, Indonesia (Southeast Asia region, Pacific Asia market). Scheduled shipping was 4 days; actual shipping took 3 days (1 day early). Delivery status: Advance shipping (late-delivery risk flag = 0). Order status: COMPLETE.
- **Summary documents.** Computed from `golden_source_full.csv` (all 180k rows). **~200 words each** (D2).
  - **Content (fixed slots):** scope and n (items and orders); delivery-status mix (late / advance / on-time / cancelled, as % and counts); late-delivery rate; mean scheduled vs actual shipping days and mean delay; shipping-mode mix; gross sales, net sales, total profit, profit ratio; top/bottom sub-groups where relevant; date span.
  - **Generation:** a deterministic Python template fills the slots, with no LLM, so every number is exact. Optional comparison sentences are added until the text is 180–220 words. A word-count check enforces the range.
  - **Inventory (exactly 50):**

  | Type | Grouping | Docs |
  |---|---|---|
  | Shipping mode | All 4 modes | 4 |
  | Customer segment | All 3 segments | 3 |
  | Geography: market | All 5 markets | 5 |
  | Geography: region | Top 8 Order Regions by item count | 8 |
  | Profitability | By Delivery Status (late / advance / on-time / cancelled) | 4 |
  | Temporal | By year (2015, 2016, 2017, 2018-Jan) | 4 |
  | Department | All 11 departments | 11 |
  | Category | Top 11 categories by item count | 11 |
  | **Total** | | **50** |

  So the **knowledge base = 100 documents** (50 order + 50 summary). The remaining 15 regions, 39 categories, all countries and all products have **no** summary. These gaps are used deliberately as material for the *absent-entity* unanswerable questions.
  - The selection rule ("top N by item count") is deterministic and recorded in the manifest.
- **Document IDs.** Deterministic, e.g. `ORD-77202`, `CAT-sporting-goods`, `GEO-MKT-pacific-asia`, `SHIP-standard-class`, `SEG-consumer`, `PROF-late-delivery`, `TIME-2017-Q4`.
- **Metadata** (stored, not embedded): `doc_id`, `doc_type`, `evidence_level` (order / summary), `order_id`, `category`, `market`, `region`, `delivery_status`, `shipping_mode`, `risk_level`, `date_from`, `date_to`, `n_records`.
- **`verify.py`** recomputes every number in every document from the matching golden source file (orders vs full) and fails the build on any mismatch (§7.6, "checked programmatically"). It also checks summary word counts (180–220).
- **Numeric formatting rule.** Applies across the KB and reference answers: money to 2 dp, rates to 1 dp %, days as integers. The numerical-accuracy metric depends on consistent formatting.
- **DoD:** `data/kb/documents.jsonl` is written, `verify.py` reports 0 mismatches, and a document-count table is produced for the thesis.

### WP3. Chunking, embedding, indexing *(§7.7)*
- 1 document = 1 chunk. Order docs are ~80–150 words and summaries are ~200 words, so **no splitting is needed**. This also means `doc_id` = `chunk_id`, which keeps citation and evidence matching exact. `RecursiveCharacterTextSplitter` (1,500 characters, 150 overlap) stays only as a safety net for any document over the limit. Child chunks inherit `doc_id#1`, `#2`.
- Assert that no document exceeds the embedding model's max sequence length (see the MiniLM note in Section 2).
- Embed with the pilot-chosen model and store in Chroma (`hnsw:space = cosine`). Persist to `data/vectorstore/`.
- Build the BM25 index over the **same** chunk texts (lower-case, simple tokeniser, no stemming unless the pilot shows a gain). Pickle it alongside Chroma.
- **DoD:** both indexes hold identical chunk-ID sets (asserted).

### WP4. The four RAG pipelines *(§7.9, Objective 2)*

All four implement one interface:

```python
class RAGPipeline:
    name: str
    def retrieve(self, query: str) -> RetrievalResult   # chunks, scores, timings
    def answer(self, query: str) -> RAGResponse         # + generation, tokens, latency
```

`answer()` is **shared code**: same prompt builder, same generator call, same final `k`. Only `retrieve()` differs. This enforces the controlled-variable design in Table 7.1.

| Pipeline | `retrieve()` logic | Parameters (defaults, fixed after pilot) |
|---|---|---|
| **Naïve** | Embed query → Chroma cosine top-k | k = 5 |
| **Hybrid** | Dense top-N ∥ BM25 top-N → RRF score = Σ 1/(60 + rank) → top-k | N = 20, RRF c = 60, k = 5 |
| **Multi-Query** | Groq generates 3 rephrasings → retrieve top-k for the original plus each rephrasing → dedupe by `doc_id` → rank by max cosine score → top-k | 3 variants, k = 5 |
| **Reranking** | Dense top-N → cross-encoder scores (query, chunk) pairs → top-k | N = 20, k = 5 |
| **No-retrieval baseline** (D7) | Returns no chunks. The generator gets the question only | – |

- Every RAG pipeline passes **exactly k = 5** chunks to the generator, so context size is controlled.
- **Baseline prompt:** the same system prompt, with the context block replaced by "No documents were retrieved." Everything else is identical: model, temperature, seed, max_tokens, refusal string. The baseline isolates *the effect of retrieval itself*. The expected result is that it either refuses or hallucinates DataCo-specific facts, which gives the RAG comparison a lower bound.
- Timings are recorded separately: `t_retrieval`, `t_expansion` (Multi-Query), `t_rerank` (Reranking), `t_generation`, `t_total`. Generator and expansion token usage come from the Groq response `usage`.
- **Multi-Query rewriting vs answer generation are kept separate.** Both use GPT-OSS 120B, but they are two distinct calls with their own prompt files (`multiquery_expand.txt` vs `system_answer.txt`), their own log records (`call_role: "query_rewrite"` vs `"answer_generation"`), and their own token, latency and cost fields. The rephrasings are stored in the response row. Efficiency tables report rewrite cost and answer cost separately, as well as the total.
- Generator settings: `openai/gpt-oss-120b`, `temperature = 0`, fixed `seed`, fixed `max_tokens`, fixed `reasoning_effort` (GPT-OSS models emit reasoning tokens, so log them separately).
- **Prompt** (`system_answer.txt`), per §7.10:
  - Answer only from the provided DataCo documents.
  - Cite `[DOC-ID]` after every claim.
  - Describe observed patterns; do not assert causation.
  - If the documents do not contain the answer, reply with exactly: `"I cannot answer this question because the retrieved DataCo evidence does not contain enough information."` A fixed refusal string makes refusal detection deterministic.
- **DoD:** each pipeline answers 5 smoke questions. Unit tests cover RRF maths, dedupe and the max-score merge.

### WP5. Golden evaluation dataset with Gemini 3.7 Flash *(§7.8, Objective 3)*

The proposal (§7.8.2) says reference answers must come from pandas queries, not humans, to avoid errors. The new requirement is to build the golden dataset with Gemini 3.7 Flash. The two are reconciled by **separating language from numbers**:

| Step | Who | What |
|---|---|---|
| 1. Fact sheets | **pandas** (`facts.py`) | For each question type, compute the exact facts: from `golden_source_orders.csv` for order-level types, from `golden_source_full.csv` for summary types. Example: late rate by shipping mode, with the evidence `doc_id`s that hold those facts |
| 2. Authoring | **Gemini 3.7 Flash** (structured JSON output, temperature 0) | Given a fact sheet and a question-type spec, write a natural question, a reference answer using **only** the fact-sheet values, a list of atomic claims, and the evidence `doc_id`s used |
| 3. Validation | **Code** (`validate.py`) | Every number in the reference answer must match a fact-sheet value (tolerance per the formatting rule). Every evidence ID must exist in the KB. The answer must be answerable from the evidence docs alone. Failures are regenerated (max 3 tries), then dropped |
| 4. Unanswerable set (24) | Gemini proposes, code verifies | Two kinds, 12 each. **(a) Absent attribute:** weather, carrier/courier names, customer reviews, warehouse stock levels, fuel cost, return reasons. **(b) Absent entity / out-of-range:** order IDs not among the 50 sampled orders, dates after Jan 2018, categories or regions outside the summary set. Kind (b) is the harder test because retrieval *will* return similar-looking docs. Verify that no KB doc contains the key term or entity |
| 5. Pilot screening | Naïve RAG on a **separate** dev set (~20 Qs) | Rephrase or replace problematic questions. The dev set is never used in the final evaluation (§9.2, configuration selection bias) |
| 6. Freeze | `freeze.py` | Write `golden_eval.jsonl`, chmod read-only, SHA-256 in the manifest. Also save the Gemini prompts, raw outputs and model ID for the thesis appendix |

Target distribution, 120 questions. This revises Table 7.8: unanswerable goes from 12 to 24 (D8), taking 12 from the answerable types, so the total stays at 120.

| Type | Proposal n | **New n** | Evidence source |
|---|---|---|---|
| Direct factual | 15 | **13** | order docs |
| Comparative | 15 | **13** | ≥2 summary docs |
| Category-level | 12 | **11** | category / department docs |
| Geographic | 12 | **11** | market / region docs |
| Profit-related | 12 | **11** | profitability + order docs |
| Evidence-based risk explanation | 15 | **13** | summary docs (shipping mode / delay patterns) |
| Multi-condition | 15 | **13** | order docs with ≥2 filters |
| Trend | 12 | **11** | temporal docs |
| Unanswerable | 12 | **24** | none (expected refusal) |
| **Total** | 120 | **120** (96 answerable + 24 unanswerable) | |

Record schema (`golden_eval.jsonl`):

```json
{"qid": "Q017", "type": "comparative", "question": "...", "reference_answer": "...",
 "reference_claims": ["...", "..."], "reference_numbers": [38.1, 95.3],
 "evidence_doc_ids": ["SHIP-standard-class", "SHIP-first-class"],
 "answerable": true, "pandas_query": "df.groupby('shipping_mode')['late_delivery_risk'].mean()",
 "author_model": "gemini-3.7-flash", "fact_sheet_hash": "..."}
```

- **DoD:** 120 validated questions in the target distribution, a frozen file and a hash, plus a validation report (regeneration counts, drops).
- **Note for the thesis:** Gemini 3.7 Flash both authors the references and judges RAGAS (D5). This is acceptable because the judge never grades Gemini's own *answers* (all answers come from GPT-OSS 120B), and every reference number is pandas-verified. Mention it as a limitation, and use the second-judge robustness check (EXPERIMENTAL_DESIGN §8.5) to address it.

### WP6. Pilot experiments *(§7.7, §7.10, Risk "configuration selection bias")*
Run on the **dev set only**:
- Embedding model: 3 options × Naïve, scored on context recall and precision (MiniLM is expected to lose on 200-word summaries because of truncation).
- Vector DB: Chroma vs FAISS latency (expect negligible difference at 100 docs).
- Reranker: MiniLM-cross-encoder vs bge-reranker.
- Prompt wording: verify the refusal string is followed on dev unanswerable questions.
- (The generator is fixed at GPT-OSS 120B and is **not** piloted (D6). Chunking is fixed at 1 doc = 1 chunk.)

Then freeze everything into `configs/experiment.yaml` and tag the git commit `config-frozen`.
- **DoD:** a pilot results table plus a short rationale paragraph for each choice (thesis material).

### WP7. Full experimental run *(§7.2)*
- 5 conditions (4 RAG + baseline) × 120 questions = **600 responses**. Execution order is randomised per question (see EXPERIMENTAL_DESIGN §6). Each response goes to `results/runs/<run_id>/responses.jsonl`, carrying question, retrieved chunk IDs and texts, scores, answer, timings, tokens and cost.
- Retry with exponential backoff on 429 errors. Resume from the last completed `(qid, pipeline)` pair.
- **DoD:** 600 rows with no missing fields, plus a config snapshot and git hash stored in the run folder.

### WP8. Evaluation *(§7.11, Objective 4)*
- **RAGAS** (Gemini 3.7 Flash judge, temperature 0, cached; local embeddings): faithfulness, answer relevancy, context precision, context recall. Run on **answerable questions only** (96 × 4 RAG pipelines). RAGAS metrics are undefined or misleading for correct refusals.
- **Baseline scoring:** the baseline has no retrieved context, so faithfulness, context precision and context recall are undefined for it. It is scored on answer relevancy, answer correctness, numerical accuracy, refusal, and **evidence-grounded faithfulness**. That last one is faithfulness computed against the *golden evidence docs* instead of retrieved docs, and is also computed for the 4 RAGs, so all 5 conditions share one hallucination measure.
- **Custom metrics** (`custom_metrics.py`):
  - **Answer correctness:** β·SemanticSim + (1−β)·token-F1 vs the reference. β = 0.5 (fixed before the run). Use RAGAS `answer_correctness` or an own implementation, but only one of them.
  - **Hallucination rate:** per question, 1 − faithfulness. Claim-level: Σ unsupported claims / Σ claims, taken from the RAGAS faithfulness claim verdicts (enable verbose/trace output to get the counts).
  - **Numerical accuracy:** extract numbers from the answer (excluding doc IDs, order IDs and numbers copied from the question). Match them to `reference_numbers` with a rounding tolerance. Report precision (correct / generated numbers) and recall (reference numbers reproduced). **[DECISION NEEDED 11.6]**
  - **Evidence citation accuracy:** regex `\[([A-Z]+-[^\]]+)\]`.
    - (a) *validity*: cited ID ∈ retrieved IDs, as in the proposal.
    - (b) *support*: cited ID ∈ golden `evidence_doc_ids` (recommended addition).
  - **Refusal behaviour** (all 120 questions): binary `refused` from the fixed refusal string, with a fuzzy fallback. Derive refusal accuracy on unanswerable questions and false-refusal rate on answerable ones.
  - **Binary outcomes for McNemar:** `correct` (answer correctness ≥ 0.7 *and* numerical precision = 1, or a correct refusal); `hallucinated` (faithfulness < 1). Thresholds are fixed **before** the run.
- **Efficiency:** latencies, tokens, and cost (Groq price table in config; $0 on the free tier, but report token counts).
- **DoD:** `scores.parquet`, long format `(qid, pipeline, metric, value)`.

### WP9. Statistical analysis *(§7.12, Objective 5)*
See [EXPERIMENTAL_DESIGN.md §8](EXPERIMENTAL_DESIGN.md#8-statistical-analysis-plan) for the full plan. Implementation summary:
- Descriptives (mean, SD, median, IQR) and box/violin plots per metric × pipeline.
- Shapiro–Wilk (reported only).
- Friedman (`scipy.stats.friedmanchisquare`) + Kendall's W.
- If p < .05: 6 pairwise Wilcoxon tests (`zero_method="pratt"`), Holm correction (`statsmodels.stats.multitest.multipletests`), matched-pairs rank-biserial r.
- McNemar (exact when b + c < 25) on the binary outcomes, with odds ratio and Cohen's g.
- **Baseline comparison** (separate family): each RAG vs baseline, 4 paired tests per metric, Holm-adjusted. The main 4-way RAG analysis (RQ1–RQ3) is left unchanged.
- **DoD:** `stats_summary.csv` plus thesis-ready tables and figures in `results/runs/<run_id>/figures/`.

### WP10. Reporting and reproducibility *(§7.13–7.14)*
- `make all` / `scripts/run_all.py` reproduces everything from the raw CSV.
- Appendix artefacts: prompts, Gemini authoring outputs, config, hashes, environment (`pip freeze`).

---

### Progress

| WP | Status |
|---|---|
| WP0 setup | Partial: config, layout, tests, `.gitignore`, `.env.example`. API smoke test pending (needs keys) |
| WP1 data | ✅ `scripts/01_prepare_data.py`: 180,519 rows × 34 columns cleaned; 50 orders (156 item rows) sampled; both golden sources read-only and hashed |
| WP2 KB | ✅ `scripts/02_build_kb.py`: 100 docs (50 order + 50 summary, 199–219 words); 3,473 numbers verified, 0 errors; tamper tests confirm the verifier catches errors |
| WP3 onward | Not started |

## 5. Mapping to the proposal

| Proposal item | Implemented in |
|---|---|
| Objective 1: knowledge base | WP1–WP3 |
| Objective 2: four RAGs | WP4 |
| Objective 3: evaluation dataset | WP5 |
| Objective 4: metrics | WP8 |
| Objective 5: statistics | WP9 |
| RQ1: retrieval/answer quality, faithfulness | RAGAS metrics (WP8) → Friedman/Wilcoxon (WP9) |
| RQ2: hallucination, numbers, citations, refusal | Custom metrics (WP8) → Wilcoxon + McNemar (WP9) |
| RQ3: statistical significance | WP9 |

## 6. Schedule (aligned with Gantt Table 9.1, 16 periods)

| Period | Work packages |
|---|---|
| 1–2 | WP0, WP1 |
| 3–4 | WP2, WP3 |
| 5 | WP5 steps 1–4 (golden draft) + Naïve (WP4) |
| 6–8 | Hybrid, Multi-Query, Reranking (WP4) |
| 9 | WP6 pilot + prompt freeze, WP5 steps 5–6 (golden freeze) |
| 10–11 | WP7 full run, WP8 evaluation, WP9 statistics |
| 12 | Interim report |
| 13–16 | Thesis writing, WP10 |

## 7. API budget estimate

| Item | Calls (approx.) |
|---|---|
| Golden authoring (Gemini 3.7 Flash) | ~120 + regenerations ≈ 200 |
| Generation (Groq GPT-OSS 120B) | 600 + Multi-Query expansions 120 ≈ 720 |
| RAGAS judging (Gemini 3.7 Flash) | (96 × 4 RAG + 96 baseline grounded-faithfulness) × 2–4 calls per metric ≈ 4,000–8,000 |
| Pilot | ~20% extra |

The RAGAS judging volume is the bottleneck on free tiers. Groq's free-tier limits on the 120B model are also tighter than on 20B, so expect throttling across 720 calls. Mitigations: judge caching, resumable runs, and rate-limit-aware batching. The proposal's §8.4 sentence ("Groq free plan is sufficient … for RAGAS evaluation") needs updating, because the judge is Gemini.

## 8. Testing strategy
- Unit: cleaning rules, `verify.py`, RRF and merge maths, number extraction, citation regex, refusal detection, the effect-size formulas (checked against hand-computed toy examples).
- Integration: an end-to-end run on 5 questions × 4 pipelines with a mocked LLM (deterministic) in CI.

## 9. Risks added beyond Table 9.2

| Risk | Mitigation |
|---|---|
| Summaries from full data but only 50 order docs → order-level questions are about a small sample | Intended. Order docs test record-level lookup, and summaries test aggregate reasoning |
| 13 direct-factual + 13 multi-condition questions over only 50 order docs → some orders get reused | Spread questions so no order is the evidence for more than 2 questions (checked in `validate.py`) |
| Gemini authors the golden set *and* judges RAGAS → judge may favour its own phrasing | Numbers are code-verified; second-judge check on a subset (EXPERIMENTAL_DESIGN §8.5) |
| Ceiling effects: small KB (100 docs) → all pipelines retrieve well → few significant differences | Report effect sizes and CIs; a null result is a valid finding. Unanswerable kind (b) and multi-condition questions are the hardest retrieval cases |
| 200-word summaries are semantically similar to each other (same template) → dense retrieval confuses e.g. two regions | Put the entity name in the first sentence *and* the title line. BM25/Hybrid is expected to help here, which is a useful finding |
| GPT-OSS non-determinism even at temperature 0 | Fixed seed, log the system fingerprint, optional 3-repeat stability check |
| Rate limits mid-run | Resumable runner, caching |

## 10. Corrections recommended for the proposal text
These came up while planning. They are minor, but examiners may notice them:
- Dataset is 53 columns, not 52. Add `Order Zipcode`, `Sales per customer`, `Product Image` and `Benefit per order` to Table 7.3.
- Table 7.2 lists `Order Item Total` as kept, while Table 7.3 excludes it.
- Customer Country/State/City are **store** locations (US/PR only), not customer delivery geography.
- §7.12.2: r = Z/√n is the Wilcoxon *r* effect size, not the rank-biserial correlation. Matched-pairs rank-biserial = (W⁺ − W⁻)/(W⁺ + W⁻). Pick one and name it correctly. Also, "sum of positive ranks" (W⁺) and the signed-sum formula are different statistics.
- §7.12.3 Cohen's g benchmarks: 0.05 small, 0.15 medium, 0.25 large.
- §7.11.2 hallucination rate: per-question 1 − faithfulness differs from pooled claim-level rate. State which is used in each test.
- Cross-references: "table 7.7" should be Table 7.5, "table 7.8" should be 7.6, "table 7.9" should be 7.7, "table 7.10" should be 7.8, "table 7.12" should be 7.10, "table 7.13" should be 7.11. Figure refs 7.3–7.6 in §7.9 are off by one. Figure 7.4 is missing from the List of Figures.
- Typos: "casual" should be "causal" (§7.6), "Spario" should be "Spatio", "rank-bisceral" should be "rank-biserial", "benckmark", "proccess", "Mulit-Query", "Itevaluates".
- §8.4 mentions an "LLM baseline": it is now formally added (D7). Describe it in §7.2 / Table 7.1 too.
- Update the proposal to reflect D1–D8: KB composition, 200-word summaries, Order Id kept, Gemini 3.7 Flash as the RAGAS judge (proposal says 3.6), GPT-OSS 120B fixed (Table 7.10), the baseline condition, and 24 unanswerable questions (Table 7.8).

---

## 11. Decisions log & remaining questions

### Resolved

| # | Question | Decision |
|---|---|---|
| D1 | KB size / composition | **100 docs total** = 50 order docs + 50 summaries from the full 180k dataset |
| D2 | Summary length | ~200 words each (enforced 180–220) |
| D3 | Keep `Order Id`? | Yes |
| D4 | Golden dataset author | Gemini 3.7 Flash, numbers pandas-verified |
| D5 | Does RAGAS need its own LLM, and which? | RAGAS needs *an* LLM as judge (claim extraction and verification for faithfulness and context recall, relevance verdicts for context precision, question generation for answer relevancy) plus an embedding model. It does **not** need a third model: the judge reuses **Gemini 3.7 Flash**. So the project uses **2 LLMs for 3 roles** (golden authoring + judge = Gemini 3.7 Flash; answers = GPT-OSS 120B). Gemini is from a different family than the generator, so it never grades its own answers. Embeddings = the local sentence-transformer |
| D6 | Generator | GPT-OSS 120B only |
| D7 | LLM baseline | Added as a 5th condition (no retrieval) |
| D8 | Unanswerable questions | 24 (total stays 120) |

### Still open
- ~~Q-A. 50/50 split~~: confirmed.
- ~~Q-B. Multi-Query expansion model~~: confirmed GPT-OSS 120B, logged separately from answer generation.
- **Q-C. Numerical accuracy definition:** precision over numbers the model generated, recall over reference numbers, or both (plan default: report both, precision is primary)?
- **Q-D. Repeats:** a single run at temperature 0 (plan default), or 3 repeats to measure run-to-run variance?
- **Q-E. Metadata filtering:** the proposal stores metadata "to support filtering", but no pipeline filters. Plan default: metadata is used only for evaluation and analysis, not retrieval (keeps the comparison fair).
- **Q-F. Reranker model:** plan default is `cross-encoder/ms-marco-MiniLM-L-6-v2`, with the final choice made in the pilot.
