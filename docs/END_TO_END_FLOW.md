# End-to-End Flow

This document follows the system from the raw DataCo CSV to the final statistical results. For each stage it lists inputs, processing, outputs and checks.
See [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for the work packages and decisions D1–D9, and [EXPERIMENTAL_DESIGN.md](EXPERIMENTAL_DESIGN.md) for the experiment logic.

---

## 1. Big picture

```mermaid
flowchart LR
    A[Raw DataCo CSV<br/>180,519 × 53] --> B[Clean & preprocess]
    B --> FULL[(Golden source FULL<br/>180k rows, read-only)]
    B --> C[Sample 50 orders<br/>stratified, seeded]
    C --> ORD[(Golden source ORDERS<br/>~140 item rows, read-only)]
    ORD --> E1[50 order-level docs]
    FULL --> E2[50 summary docs<br/>~200 words each]
    E1 & E2 --> F[Verify every number<br/>+ word counts]
    F --> G[(Knowledge base<br/>100 docs total)]
    G --> H[Embed → Chroma]
    G --> I[BM25 index]
    FULL & ORD --> J[pandas fact sheets]
    G --> J
    J --> K[Gemini 3.7 Flash<br/>authors Q/A]
    K --> L[Code validation]
    L --> M[(Golden eval set<br/>96 answerable + 24 unanswerable)]
    H & I --> N{4 RAG pipelines<br/>+ no-retrieval baseline}
    M --> N
    N --> O[Groq GPT-OSS 120B<br/>same prompt/settings]
    O --> P[(responses.jsonl<br/>600 rows)]
    P --> Q[RAGAS — Gemini 3.7 Flash judge<br/>+ local embeddings]
    P --> R[Custom metrics]
    P --> S[Efficiency]
    Q & R & S --> T[(scores.parquet)]
    T --> U[Friedman → Wilcoxon+Holm → Cochran's Q / McNemar<br/>+ effect sizes; RAG vs baseline]
    U --> V[Tables, figures, thesis]
```

### Which model does what

There are **2 LLMs for 3 roles**. Gemini 3.7 Flash does both golden-set authoring and RAGAS judging. The embedding model and the reranker are small local models, not LLMs.

| Role | Model | Where |
|---|---|---|
| Answer generation (all 5 conditions) | Groq **GPT-OSS 120B** | Stage 7 |
| Multi-Query rephrasing | Groq **GPT-OSS 120B** (to be confirmed, Plan Q-B) | Stage 7 |
| Golden Q/A authoring | **Gemini 3.7 Flash** | Stage 5 |
| RAGAS judge | **Gemini 3.7 Flash** | Stage 8 |
| Embeddings (retrieval + RAGAS relevancy) | Local sentence-transformer (pilot: bge-small / e5-base / MiniLM) | Stages 4, 7, 8 |
| Reranker | Local cross-encoder (pilot) | Stage 7 |

The pipeline has two phases:

- **Offline (build once, then freeze):** stages 1–6. Data, KB, indexes and the golden set are built, verified, hashed and made read-only.
- **Online (the experiment):** stages 7–9. Every question goes to every condition, and the responses are scored and tested.

---

## 2. Stage-by-stage

### Stage 1: Load & clean
| | |
|---|---|
| **Input** | `Dataco Dataset/DataCoSupplyChainDataset.csv` (latin-1) |
| **Process** | Strip/rename headers. Drop PII, customer/product IDs (**keep `Order Id`**), duplicates, constants, coordinates, and the redundant columns found in profiling. Parse dates. Standardise categoricals (`EE. UU.` → `United States`). Derive `shipping_delay_days`, year/quarter/month |
| **Output** | `data/golden_source/golden_source_full.csv` (read-only) |
| **Checks** | `late_delivery_risk ⇔ delivery_status == "Late delivery"`, `sales ≈ price × qty`, no nulls in kept columns, row count logged, SHA-256 in `MANIFEST.json` |

### Stage 2: Sample 50 orders
| | |
|---|---|
| **Input** | golden_source_full.csv |
| **Process** | Stratified (delivery_status × shipping_mode) sample of **50 whole orders** (all item rows of each), fixed seed |
| **Output** | `data/golden_source/golden_source_orders.csv` (read-only) + manifest entry (order IDs, seed, hash) |
| **Checks** | Every stratum present. Later stages refuse to run if either hash changes |

### Stage 3: Textualise → knowledge base
| | |
|---|---|
| **Input** | golden_source_orders.csv → order docs; golden_source_full.csv → summary docs |
| **Process** | Deterministic templates (no LLM). 50 order docs. 50 summaries (shipping mode 4, segment 3, market 5, top-8 regions, profitability by delivery status 4, year 4, department 11, top-11 categories), each 180–220 words. Attach metadata and deterministic doc IDs |
| **Output** | `data/kb/documents.jsonl` (**100 docs**): `{doc_id, doc_type, text, metadata}` |
| **Checks** | `verify.py` re-derives every number from the right source and requires 0 mismatches. Word-count range. Doc counts per type logged |

Example order-level document:

```
[ORD-77202] Order 77202 was placed on 31 Jan 2018 (Consumer segment, DEBIT payment) for
1 × Smart watch (Fitness department, Sporting Goods category) at 327.75 with a 4% discount
(13.11), net total 314.64 and profit 91.25. Shipped by Standard Class to Bekasi, Java
Occidental, Indonesia (Southeast Asia, Pacific Asia market). Scheduled 4 days, actual 3 days
(1 day early). Delivery status: Advance shipping (late-delivery risk = 0). Order status: COMPLETE.
```

Example summary document (~200 words; numbers below are from the full dataset where verified, otherwise illustrative):

```
[SHIP-first-class] Shipping mode summary: First Class.
This summary covers all First Class shipments in the DataCo dataset between January 2015
and January 2018: 27,814 order items. First Class has a fixed scheduled shipping time of
1 day for every order. Its late-delivery rate is 95.3%, the highest of the four shipping
modes, compared with 76.6% for Second Class, 45.7% for Same Day and 38.1% for Standard
Class. Average actual shipping time was <x> days, an average delay of <y> days beyond
schedule. <n1> items were delivered late, <n2> were cancelled, and no First Class items
were recorded as shipped on time or in advance. ... [net sales, profit, profit ratio,
market mix, segment mix — filled by template to 180–220 words]
These figures describe observed patterns in the dataset and do not by themselves establish
the cause of delays.
```

### Stage 4: Embed & index
| | |
|---|---|
| **Input** | documents.jsonl |
| **Process** | 1 doc = 1 chunk (no splitting needed at ≤220 words). Embed with the pilot-selected sentence-transformer. Upsert to Chroma (cosine). Build BM25 over identical texts |
| **Output** | `data/vectorstore/` (Chroma), `bm25.pkl` |
| **Checks** | Same ID set in both indexes. No doc exceeds the model's max sequence length (MiniLM limit is 256 word-pieces) |

### Stage 5: Golden evaluation set (Gemini 3.7 Flash)

```mermaid
flowchart TD
    S1[(golden_source_orders)] --> F1[facts.py<br/>pandas fact sheet per question type]
    S2[(golden_source_full)] --> F1
    KB[(documents.jsonl)] --> F1
    F1 -->|facts + evidence doc_ids| G1[Gemini 3.7 Flash<br/>JSON: question, reference_answer,<br/>claims, numbers, evidence_ids]
    G1 --> V1{validate.py}
    V1 -->|numbers ∉ fact sheet<br/>or bad doc_id| G1
    V1 -->|ok| P1[Candidate pool: 96 answerable]
    U1[Gemini proposes 24 unanswerable<br/>12 absent attribute + 12 absent entity] --> V2{absence check:<br/>no KB term/entity match}
    V2 -->|ok| P1
    P1 --> D1[Separate dev/pilot set ~20 Qs]
    P1 --> E1[Eval 120 Qs]
    D1 --> PL[Pilot with Naïve RAG<br/>→ rephrase/replace]
    PL --> E1
    E1 --> FR[(golden_eval.jsonl<br/>read-only + hash)]
```

Gemini writes the **language**. pandas supplies every **number**, and code checks that every number Gemini wrote matches.

### Stage 6: Pilot & freeze configuration
Dev set only: choose the embedding model and the reranker, and check refusal-prompt compliance. The generator is fixed (GPT-OSS 120B). Write `configs/experiment.yaml`, then tag the commit `config-frozen`.

### Stage 7: Online query path (per question × per condition)

```mermaid
flowchart LR
    Q[Question] --> R1
    subgraph Retrieval [retrieve — the ONLY part that differs]
      R1{condition}
      R1 -->|Naïve| N1[dense top-5]
      R1 -->|Hybrid| H1[dense top-20 ∥ BM25 top-20] --> H2[RRF c=60] --> H3[top-5]
      R1 -->|Multi-Query| M1[GPT-OSS 120B: 3 rephrasings] --> M2[dense top-5 × 4 queries] --> M3[dedupe, max score] --> M4[top-5]
      R1 -->|Reranking| K1[dense top-20] --> K2[cross-encoder] --> K3[top-5]
      R1 -->|Baseline| B1[no retrieval:<br/>'No documents were retrieved.']
    end
    N1 & H3 & M4 & K3 & B1 --> P[Shared prompt builder<br/>same system prompt]
    P --> G[Groq GPT-OSS 120B<br/>temp 0, fixed seed, max_tokens]
    G --> O[Answer with DOC-ID citations<br/>or fixed refusal string]
    O --> L[(responses.jsonl)]
```

Each logged row contains:

```json
{"run_id": "...", "qid": "Q017", "pipeline": "hybrid",
 "retrieved": [{"doc_id": "SHIP-first-class", "score": 0.031, "rank": 1, "text": "..."}],
 "answer": "...", "refused": false,
 "timing_ms": {"retrieval": 41, "expansion": 0, "rerank": 0, "generation": 820, "total": 875},
 "tokens": {"prompt": 1210, "completion": 180, "reasoning": 95},
 "model": "openai/gpt-oss-120b", "config_hash": "..."}
```

### Stage 8: Evaluation

```mermaid
flowchart LR
    R[(responses.jsonl)] --> A{answerable?}
    A -->|yes, 96 × 4 RAG| RG[RAGAS, Gemini 3.7 Flash judge:<br/>faithfulness, answer relevancy,<br/>context precision, context recall]
    A -->|yes, 96 × 5 incl. baseline| CM[answer correctness, numerical acc.,<br/>citation acc., answer relevancy,<br/>evidence-grounded faithfulness]
    A -->|all 120 × 5| RF[refusal detection:<br/>correct refusal / false refusal]
    R --> EF[efficiency: latencies, tokens, cost]
    RG & CM & RF & EF --> SC[(scores.parquet<br/>qid, pipeline, metric, value)]
```

*Evidence-grounded faithfulness* = RAGAS faithfulness computed against the **golden evidence docs** instead of the retrieved docs. It is the one hallucination measure defined for all 5 conditions, including the baseline, which has no retrieved context.

### Stage 9: Statistics & reporting
`scores.parquet` → descriptives and plots → Shapiro–Wilk (reported only).

- **Analysis A (RQ1–3, the 4 RAGs):** Friedman + Kendall's W → 6 Wilcoxon pairs (Holm) + rank-biserial r. Binary outcomes: Cochran's Q → McNemar (Holm) + OR / Cohen's g.
- **Analysis B (retrieval effect):** each RAG vs baseline, 4 paired tests per metric (Holm).

Outputs: `stats_summary.csv`, figures, thesis tables.

---

## 3. Artefact lineage (what depends on what)

| Artefact | Built from | Frozen? | Hash in manifest |
|---|---|---|---|
| golden_source_full.csv | raw CSV + cleaning code | ✔ read-only | ✔ |
| golden_source_orders.csv | full + seed | ✔ read-only | ✔ |
| documents.jsonl | both golden sources + templates | ✔ | ✔ |
| vectorstore / bm25 | documents + embedding model | ✔ | ✔ |
| golden_eval.jsonl | golden sources + KB + Gemini outputs + validation | ✔ read-only | ✔ |
| experiment.yaml | pilot results | ✔ (git tag) | ✔ |
| responses.jsonl | all of the above + Groq | per run | run_id |
| scores / stats | responses + judge | per run | run_id |

If any upstream hash changes, every downstream artefact must be rebuilt. `run_all.py` checks this and refuses to mix artefacts from different builds.

## 4. Commands (target)

```bash
python scripts/01_prepare_data.py        # Stages 1–2
python scripts/02_build_kb.py            # Stage 3
python scripts/03_build_indexes.py       # Stage 4
python scripts/04_build_golden.py        # Stage 5 (Gemini 3.7 Flash)
python scripts/05_pilot.py               # Stage 6 (dev set only)
python scripts/06_run_experiment.py      # Stage 7 (600 responses, resumable)
python scripts/07_evaluate.py            # Stage 8 (RAGAS + custom, cached)
python scripts/08_statistics.py          # Stage 9
python scripts/run_all.py                # everything, with hash checks
```
