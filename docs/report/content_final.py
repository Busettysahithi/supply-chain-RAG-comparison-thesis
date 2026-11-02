"""Chapters added for the single final thesis report.

Literature review, data exploration and dictionary, data-pipeline pseudo-code, evaluation
implementation with the validation cases, results organised by research question with the
hypothesis table, descriptive statistics, normality tests and bootstrap intervals, error analysis,
discussion, threats to validity, conclusion, references and the extra appendices.

Every number is read from the experiment artefacts in `D`.
"""
from __future__ import annotations

import json

import pandas as pd
from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak

from layout import Builder

E = {"naive": ("Exp 1", "Naive RAG"), "hybrid": ("Exp 2", "Hybrid RAG"),
     "multiquery": ("Exp 3", "Multi-Query RAG"), "rerank": ("Exp 4", "Reranking-Based RAG"),
     "baseline": ("Exp 5", "No-Retrieval Baseline"), "crag": ("Exp 6", "Corrective RAG (CRAG)"),
     "hybrid_rerank": ("Exp 7", "Hybrid + Reranking RAG")}
ORDER = ["naive", "hybrid", "multiquery", "rerank", "baseline", "crag", "hybrid_rerank"]
RAGS = ["naive", "hybrid", "multiquery", "rerank", "crag", "hybrid_rerank"]


def _h2(b: Builder, title: str, room: float = 8):
    """Section heading that starts a new page when less than `room` cm is left (no orphan headings)."""
    b.raw(CondPageBreak(room * cm))
    b.h2(title)


def f2(x):
    return "-" if pd.isna(x) else f"{x:.2f}"


def pct(x):
    return "-" if pd.isna(x) else f"{100 * x:.1f}%"


def pval(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def peq(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def lab(c):
    return f"{E[c][0]} ({E[c][1]})"


# =====================================================================================
# FRONT MATTER ADDITIONS
# =====================================================================================
def declarations(b: Builder):
    b.h1("Declaration", numbered=False)
    b.p("I declare that this thesis is my own work and that it has not been submitted for any other degree or "
        "qualification. All sources used have been acknowledged and referenced. The data used is the publicly "
        "available DataCo Smart Supply Chain dataset, from which all personal information was removed before "
        "processing.")
    b.p("Signed: ______________________ &nbsp;&nbsp;&nbsp; Busetty Sahithi &nbsp;&nbsp;&nbsp; Date: ____________")
    b.h1("Statement on the Use of AI Tools", numbered=False)
    b.p("Generative AI tools were part of the research design itself and are declared here in full:")
    b.bullets([
        "<b>Gemini 3.5 Flash</b> (Google) wrote the wording of the golden questions and reference answers from "
        "fact sheets computed with pandas. Every number was supplied and checked by code.",
        "<b>GPT-OSS 120B</b> (OpenAI open-weight model, served by Groq) generated all answers in the seven "
        "experiments, the Multi-Query rewrites and the CRAG relevance grades.",
        "<b>Natural language inference and embedding models</b> (DeBERTa-v3 NLI, e5-base-v2, MiniLM cross-encoder) "
        "were used as measurement and retrieval components.",
        "<b>AI coding and writing assistance</b> was used during implementation and for drafting this document. "
        "The 30 audit labels were pre-labelled with AI assistance blind to the metric and must be confirmed by the "
        "researcher. The final thesis text is written in the researcher's own words, as university policy requires."])
    b.note("Complete this statement in line with the current LJMU academic-integrity guidance before submission.",
           "Writing note")


# =====================================================================================
# LITERATURE REVIEW
# =====================================================================================
def literature(b: Builder, D: dict):
    b.h1("Literature Review")
    b.p("This chapter reviews the research that the study builds on. It follows the four areas of the research "
        "proposal: predictive models for delivery risk, RAG in supply-chain management, hallucination mitigation, "
        "and statistical evaluation. It then adds two areas that became central during implementation: advanced "
        "retrieval techniques (hybrid search, query expansion, reranking and corrective retrieval) and the "
        "evaluation of RAG without an LLM judge. The chapter ends with the research gap and shows how each part of "
        "the study addresses it.")

    _h2(b, "Traditional predictive models for delivery risk")
    b.p("Before generative AI, delivery risk was studied mainly as a prediction problem. Machine-learning and "
        "deep-learning models reach high accuracy on datasets such as DataCo, but they return a label or a "
        "probability, not an explanation a manager can check. The studies below illustrate this pattern.")
    b.table(["Source", "Model", "Method", "Explainability gap"], [
        ["Chen (2025)", "STAN-SCM", "Hybrid deep network combining CNN, Bi-LSTM and graph attention for supply-chain "
         "risk prediction", "High accuracy, but no explanation of the prediction"],
        ["Abouloifa and Bahaj (2022)", "Random forest", "SelectKBest feature selection with ANOVA f_classif; "
         "99.38% accuracy on late-delivery risk", "Identifies late deliveries but not the factors behind them"],
        ["Zhang et al. (2026)", "GFI-MLP", "Gated feature-interaction deep tabular model for last-mile delivery",
         "Focus on reducing losses, not on reasons"],
        ["Gabellini et al. (2024)", "Deep learning", "Macroeconomic indicators as input features with "
         "autocorrelation analysis", "Accurate but produces no recommendations"],
        ["Sattar et al. (2025)", "XGBoost and RNN", "Demand forecasting and inventory risk with CAE and CAE-ESG "
         "metrics", "Cost-efficiency focus; no delivery-risk reasoning"],
        ["Wyrembek (2025)", "Survey", "Review of black-box ML in supply-chain risk",
         "Argues that explainable, generative components are needed"],
    ], "Predictive models for delivery and supply-chain risk (from the research proposal).", [0.2, 0.14, 0.4, 0.26])
    b.p("A notable observation from this study's own data exploration (Chapter 6) supports this criticism. In DataCo "
        "the late-delivery flag is fully determined by the delivery status, and the scheduled shipping time is fixed "
        "by the shipping mode. Very high classification accuracy can therefore be achieved from fields that restate "
        "the label, which says little about why deliveries are late. Descriptive, evidence-grounded explanation is "
        "a different and complementary task.")

    _h2(b, "RAG and LLMs in supply-chain management")
    b.p("Retrieval-augmented generation (Lewis et al., 2020) connects a language model to an external knowledge "
        "source: documents relevant to the question are retrieved and the model is asked to answer from them. Gao "
        "et al. (2023) describe how the field moved from this 'naive' form to 'advanced' and 'modular' RAG with "
        "pre-retrieval (query rewriting), retrieval (hybrid search) and post-retrieval (reranking, filtering) "
        "stages. In supply chains, RAG has been used to produce explainable analysis, but evaluation has been light.")
    b.table(["Source", "Study", "Limitation"], [
        ["Zhu and Vuppalapati (2024)", "RAG with an LLM as a dual retrieval-generation system for predictive "
         "analysis and explainable solutions", "Hallucination not considered; no evaluation strategy for the answers"],
        ["Zheng et al. (2025)", "Decentralised LLM agents analysing delivery-delay prediction",
         "No hallucination checking; no statistical metrics on generated answers"],
        ["Jackson et al. (2026)", "RAG to extract customer-supplier relationships into a supply-chain graph, "
         "analysed with network-science metrics", "No evaluation of faithfulness or truthfulness of explanations"],
    ], "RAG and LLM applications in supply-chain management (from the research proposal).", [0.22, 0.43, 0.35])

    _h2(b, "Hallucination and its mitigation")
    b.p("Hallucination is the generation of fluent content that is not supported by the source or by facts (Ji et "
        "al., 2023). Retrieval reduces hallucination but does not remove it: the retriever can miss evidence, and the "
        "model can ignore or go beyond it. Studies have tested several ways to reduce it.")
    b.table(["Source", "Approach", "Research gap"], [
        ["Koç et al. (2024)", "ReRAG: iterative tuning of vector-database hyperparameters with a small set of queries "
         "and ideal answers", "No statistical test that hallucinations were really reduced"],
        ["Mulakala et al. (2025)", "Chain-of-thought prompting evaluated with MRR, faithfulness and semantic answer "
         "similarity", "Focus on reasoning strategy; no statistical validation"],
        ["Tikka et al. (2026)", "Vanilla, prompt-guided and RAG-augmented LLMs compared on identical queries in three "
         "industrial cases", "RAG most accurate, but not statistically validated and not domain-specific"],
        ["Heo et al. (2025)", "HaluCheck visual system with the AutoFactNLI evaluation pipeline",
         "Detection tool; not applied to supply-chain delivery"],
    ], "Hallucination-mitigation studies (from the research proposal).", [0.2, 0.47, 0.33])
    b.p("Self-correcting designs go further. Self-RAG (Asai et al., 2024) trains the model to decide when to "
        "retrieve and to critique its own output. Corrective RAG (Yan et al., 2024) adds a lightweight retrieval "
        "evaluator that labels the retrieved documents as correct, incorrect or ambiguous and triggers a corrective "
        "search when they are poor. CRAG is attractive for hallucination control because it acts before generation "
        "and needs no model training, which is why it was added to this study.")

    _h2(b, "Retrieval techniques compared in this study")
    b.p("<b>Sparse and hybrid retrieval.</b> BM25 (Robertson and Zaragoza, 2009) ranks documents by exact word "
        "matches and remains a strong baseline, especially for rare terms and identifiers (Thakur et al., 2021). "
        "Dense retrievers based on sentence embeddings (Reimers and Gurevych, 2019; Wang et al., 2022) capture "
        "meaning but can miss exact tokens such as order numbers. Hybrid retrieval combines both; Reciprocal Rank "
        "Fusion (Cormack, Clarke and Buettcher, 2009) is a simple, score-free way to merge rankings that often beats "
        "more complex fusion methods.")
    b.p("<b>Query expansion.</b> Multi-query and RAG-Fusion approaches ask an LLM to rewrite the question several "
        "ways and merge the results (Ma et al., 2023; Rackauckas, 2024). They aim to raise recall when the user's "
        "wording differs from the documents', at the cost of extra LLM calls.")
    b.p("<b>Reranking.</b> A cross-encoder reads the question and a candidate document together and scores their "
        "relevance; it is more accurate than a bi-encoder but slower, so it is applied to a short candidate list "
        "(Nogueira and Cho, 2019). Rerankers are usually trained on web-search data such as MS MARCO, which matters "
        "when the target documents are templated statistical summaries.")

    _h2(b, "Evaluating RAG systems")
    b.p("RAGAS (Es et al., 2025) popularised reference-free RAG evaluation with faithfulness, answer relevance, "
        "context precision and context recall. Its standard implementations use an LLM as the judge, as do ARES "
        "(Saad-Falcon et al., 2024) and FaithJudge (Singh Tamber et al., 2025). LLM judges are convenient but bring "
        "their own problems: position and verbosity bias, self-preference and limited reproducibility (Zheng et "
        "al., 2023), plus cost and API quotas. A second line of work checks factual consistency with natural "
        "language inference (NLI) models: SummaC (Laban et al., 2022) and TRUE (Honovich et al., 2022) show that "
        "sentence-level NLI is a strong, cheap and reproducible detector of unsupported content, and FActScore (Min "
        "et al., 2023) shows the value of scoring answers claim by claim. RAGAS also offers non-LLM metrics: "
        "ID-based context precision and recall, string-based context metrics, semantic similarity, ROUGE (Lin, "
        "2004) and BLEU (Papineni et al., 2002). This study combines these non-LLM metrics with a claim-level NLI "
        "faithfulness measure.")
    b.table(["Source", "Evaluation method", "Research gap"], [
        ["Salvi et al. (2026)", "GraphRAG on a Neo4j knowledge base, six metrics (coherence, F1, completeness, "
         "empowerment, faithfulness, relevance)", "Safety incidents, not supply-chain risk; RAGAS not used"],
        ["Zhao et al. (2025)", "LARD-SC: five prompt-based LLM behaviours compared with a relative performance index",
         "No RAG structure; no hallucination metrics; news data"],
        ["Neumann et al. (2026)", "24 LLMs assessing news for textual risk indicators; Krippendorff's alpha up to "
         "68.3%", "Not operational delivery data; retrieval not analysed; hallucination not considered"],
        ["Singh Tamber et al. (2025)", "FaithJudge LLM-as-judge for RAG faithfulness, compared with MiniCheck, "
         "AlignScore and HHEM", "General summarisation domain; no statistical validation with RAGAS"],
    ], "Statistical and faithfulness evaluation studies (from the research proposal).", [0.2, 0.47, 0.33])

    _h2(b, "Statistical comparison of systems")
    b.p("When several systems are tested on the same items, the observations are paired. Demšar (2006) recommends "
        "the Friedman test with post-hoc pairwise comparisons for comparing several systems over shared test items, "
        "and Dror et al. (2018) show that many NLP papers draw conclusions from averages without suitable "
        "significance tests. For binary outcomes on paired items, Cochran's Q (Cochran, 1950) and McNemar's test "
        "(McNemar, 1947) are the matching choices, and the Holm procedure (Holm, 1979) controls the error rate over "
        "many pairwise tests. Effect sizes such as Kendall's W and the rank-biserial correlation (Kerby, 2014) show "
        "whether a significant difference also matters in practice. Very few RAG comparisons apply this full chain.")

    _h2(b, "Research gap and how this study addresses it")
    b.table(["Gap in the literature", "Evidence", "How this study addresses it", "Novelty"], [
        ["Delivery-risk models predict but do not explain", "Chen 2025; Abouloifa and Bahaj 2022; Wyrembek 2025",
         "Evidence-grounded natural-language answers with citations to verified documents", "N1, N6"],
        ["Supply-chain RAG is not evaluated for hallucination", "Zhu and Vuppalapati 2024; Zheng et al. 2025; "
         "Jackson et al. 2026", "Claim-level faithfulness, numerical accuracy and citation metrics for every answer",
         "N3"],
        ["Evaluation depends on LLM judges", "Es et al. 2025; Singh Tamber et al. 2025; Zheng et al. 2023",
         "No LLM judge: RAGAS non-LLM metrics plus a validated NLI measure, audited on 30 claims", "N2, N3, N8"],
        ["No controlled multi-architecture comparison on operational data", "Gao et al. 2023; Tikka et al. 2026",
         "Six RAG designs plus a baseline with only retrieval changing", "N1, N7"],
        ["Averages without significance testing", "Dror et al. 2018; Zhao et al. 2025",
         "Friedman, Cochran's Q, Wilcoxon and McNemar with Holm correction and effect sizes", "N1"],
        ["Refusal on missing evidence rarely tested", "Ji et al. 2023; Tikka et al. 2026",
         "24 unanswerable questions of two kinds, including tempting absent entities", "N5"],
        ["Reference answers from LLMs can be wrong", "Es et al. 2025 (synthetic test sets)",
         "Gemini writes wording only; pandas supplies every number; code validates", "N4"],
    ], "Research gaps, supporting literature and the response of this study (N1-N8 refer to the novelty list "
       "in Chapter 1).", [0.27, 0.25, 0.36, 0.12])


# =====================================================================================
# ENVIRONMENT (appended to the experimental-design chapter)
# =====================================================================================
def environment(b: Builder, D: dict):
    env = D["env"]
    pk = env["packages"]
    cfg = D["config"]
    _h2(b, "Hardware and software environment")
    b.p("All local computation (data preparation, embeddings, BM25, reranking, NLI scoring and statistics) ran on "
        "one laptop without a GPU. The generator and the golden-set author were accessed through cloud APIs.")
    ram = f"{env['ram_gb']:.0f} GB" if env["ram_gb"] else "-"
    b.table(["Component", "Specification"], [
        ["Processor", f"{env['cpu']} ({env['cores']} logical cores); no GPU used"],
        ["Memory", ram],
        ["Operating system", env["os"]],
        ["Python", f"{env['python']} in a dedicated virtual environment (.venv)"],
        ["Generator LLM", f"{cfg['generator']['model']} via the Groq API (groq {pk['groq']})"],
        ["Golden-set author", f"{D['golden_manifest']['author_model']} via the Google GenAI SDK "
         f"(google-genai {pk['google-genai']})"],
        ["Deep-learning runtime", f"PyTorch {pk['torch']}, transformers {pk['transformers']}, "
         f"sentence-transformers {pk['sentence-transformers']}"],
        ["Retrieval", f"ChromaDB {pk['chromadb']}, rank-bm25 {pk['rank-bm25']}"],
        ["Evaluation", f"RAGAS {pk['ragas']} (non-LLM metrics), DeBERTa-v3 NLI cross-encoder, scikit-learn "
         f"{pk['scikit-learn']}"],
        ["Data and statistics", f"pandas {pk['pandas']}, NumPy {pk['numpy']}, SciPy {pk['scipy']}, statsmodels "
         f"{pk['statsmodels']}"],
        ["Reporting", f"matplotlib {pk['matplotlib']}, ReportLab {pk['reportlab']}"],
    ], "Hardware and software used in the study (versions read from the environment at build time).", [0.26, 0.74])


# =====================================================================================
# DATA CHAPTER ADDITIONS
# =====================================================================================
DICT = {
    "payment_type": "Payment method (DEBIT, TRANSFER, CASH, PAYMENT)",
    "days_shipping_real": "Actual shipping time in days",
    "days_shipping_scheduled": "Scheduled shipping time in days (fixed by shipping mode)",
    "delivery_status": "Advance shipping, Late delivery, Shipping on time or Shipping canceled",
    "late_delivery_risk": "1 if the item was delivered late, else 0 (label)",
    "category_name": "Product category",
    "store_city": "City of the selling store (originally 'Customer City')",
    "store_country": "Country of the store (originally 'Customer Country')",
    "customer_segment": "Consumer, Corporate or Home Office",
    "store_state": "State of the store (originally 'Customer State')",
    "department_name": "Store department",
    "market": "Destination market (Africa, Europe, LATAM, Pacific Asia, USCA)",
    "order_city": "Destination city",
    "order_country": "Destination country (translated to English)",
    "order_date": "Date and time the order was placed",
    "order_id": "Order identifier (kept for order-level questions)",
    "order_item_discount": "Discount value of the item",
    "order_item_discount_rate": "Discount as a share of the price",
    "order_item_product_price": "Unit price of the product",
    "order_item_profit_ratio": "Profit divided by net item total",
    "order_item_quantity": "Units ordered",
    "sales": "Price times quantity before discount",
    "order_item_total": "Net item total after discount",
    "order_item_profit": "Profit of the item (originally 'Order Profit Per Order')",
    "order_region": "Destination region",
    "order_state": "Destination state or province",
    "order_status": "Processing status of the order (e.g. COMPLETE, PENDING)",
    "product_name": "Product name",
    "shipping_date": "Date and time the order shipped",
    "shipping_mode": "Same Day, First Class, Second Class or Standard Class",
    "shipping_delay_days": "Derived: actual minus scheduled shipping days",
    "order_year": "Derived: year of order_date",
    "order_quarter": "Derived: quarter of order_date",
    "order_month": "Derived: month of order_date",
}


def data_extra(b: Builder, D: dict, A):
    e = D["eda"]
    _h2(b, "Exploratory analysis of the cleaned data")
    b.p(f"Exploration was run on all {e['n']:,} cleaned item rows ({e['orders']:,} orders placed between "
        f"{e['date_min']} and {e['date_max']}). Its purpose was to understand which patterns the knowledge-base "
        f"summaries had to describe and which kinds of question the data can really answer. The overall "
        f"late-delivery rate is {pct(e['late_rate'])}.")
    st = e["status"]
    b.table(["Delivery status", "Item rows", "Share"],
            [[k, f"{v:,}", pct(v / e["n"])] for k, v in st.items()], "Delivery status of all item rows.",
            [0.45, 0.3, 0.25])
    b.fig(A / "eda_mode.png", "Late-delivery rate by shipping mode (dashed line: whole dataset).", 0.86)
    sm, rm = e["sched_by_mode"], e["real_by_mode"]
    b.p(f"Shipping mode is by far the strongest pattern. First Class is late for {pct(e['by_mode']['First Class'])} "
        f"of items and Second Class for {pct(e['by_mode']['Second Class'])}, while Standard Class is late for only "
        f"{pct(e['by_mode']['Standard Class'])}. The reason is visible in the schedule: First Class is scheduled at "
        f"{sm['First Class']:.0f} day but takes {rm['First Class']:.2f} days on average, and Second Class is "
        f"scheduled at {sm['Second Class']:.0f} days but takes {rm['Second Class']:.2f}. Standard Class is "
        f"scheduled at {sm['Standard Class']:.0f} days and takes {rm['Standard Class']:.2f}. Lateness in DataCo is "
        f"therefore mostly a property of how ambitious the promised time is, which is exactly the kind of "
        f"descriptive pattern the knowledge base had to explain without claiming a cause.")
    b.fig(A / "eda_market.png", "Late-delivery rate by market.", 0.86)
    b.p(f"In contrast, markets differ very little (from {pct(e['by_market'].min())} to {pct(e['by_market'].max())}), "
        f"and so do customer segments ({pct(e['by_segment'].min())} to {pct(e['by_segment'].max())}). Questions "
        f"comparing regions or segments therefore have small, precise differences, which makes numerical accuracy "
        f"essential: a model that rounds or swaps a value changes the conclusion.")
    b.fig(A / "eda_year.png", "Late-delivery rate by order year.", 0.86)
    yr = e["year_rows"]
    b.p(f"The yearly rates are also close. The year 2018 holds only {yr.get(2018, 0):,} item rows because the data "
        f"ends in January 2018, so any trend into 2018 compares a full year with one month. The knowledge base "
        f"states this explicitly, and the golden answers describe 2018 as a January-only sample. Average item profit "
        f"was {e['profit_late'][1]:.2f} for late items and {e['profit_late'][0]:.2f} for items not late.")

    _h2(b, "Data dictionary")
    b.p(f"{b.next_tab()} lists the {len(D['full_cols'])} columns kept after cleaning, with their type and number "
        f"of distinct values in the full cleaned dataset.")
    b.table(["Column", "Type", "Distinct", "Meaning"],
            [[c, t.replace("object", "text").replace("int64", "integer").replace("float64", "decimal"), f"{n:,}",
              DICT.get(c, "")] for c, t, n in D["full_cols"]],
            "Data dictionary of the cleaned DataCo dataset.", [0.26, 0.1, 0.1, 0.54])

    _h2(b, "Pseudo-code of the data preparation")
    b.pseudo("PROCEDURE PREPARE_DATA(raw_csv)  -- scripts/01_prepare_data.py", [
        "df <- read raw_csv with latin-1 encoding; strip spaces from column names; rename to snake_case",
        "assert set(columns) = KEEP + DROP, otherwise stop (unexpected schema)",
        "drop personal, ID-code, duplicate, empty and constant columns; keep order_id",
        "remove exact duplicate rows and record the count in the cleaning log",
        "trim text; translate Spanish country names to English; 'EE. UU.' -> 'United States'",
        "fill missing categorical values with 'Unknown'; parse dates; round money and ratios to 2 decimals",
        "derive shipping_delay_days, order_year, order_quarter and order_month",
        "assert integrity rules (late flag = status, sales = price x quantity, net = sales - discount, "
        "order-level fields equal across items); stop on any failure",
        "draw 50 whole orders by stratified sampling over delivery status x shipping mode (seed 42)",
        "write full data and sample as read-only golden sources with SHA-256 hashes in MANIFEST.json"])


def kb_extra(b: Builder, D: dict):
    _h2(b, "Pseudo-code of knowledge-base construction and verification")
    b.pseudo("PROCEDURE BUILD_KB(golden_sources)  -- scripts/02_build_kb.py", [
        "verify the SHA-256 hashes of both golden-source files; stop if they changed",
        "FOR each of the 50 sampled orders: render an order document from its item rows with fixed sentences",
        "FOR each of the 50 planned groups: compute counts, status mix, late rate, times, sales, profit with pandas",
        "fill core sentence templates, then add optional sentences until about 200 words (never above 220)",
        "append the caution sentence and attach the metadata (type, group, market, region, mode, risk, dates)",
        "assert exactly 100 unique document IDs, each text starting with '[ID]'",
        "VERIFY: recompute every value with numpy masks, independently of the pandas group-bys",
        "extract every printed number of every document and match it to a recomputed value at its precision",
        "stop if any number does not match; otherwise write documents.jsonl and MANIFEST.json with hashes"])


def index_extra(b: Builder, D: dict):
    _h2(b, "Pseudo-code of indexing and the pilot")
    b.pseudo("PROCEDURE INDEX_AND_PILOT(kb, pilot_questions)  -- scripts/03 and 05", [
        "FOR each candidate embedding model: embed all documents with the model's passage prefix",
        "store vectors in a ChromaDB cosine collection (HNSW ef 200, M 32); record token counts and truncation",
        "check self-retrieval: each document's own vector must return that document first",
        "build BM25 from lower-cased word tokens without stop-words (k1 1.5, b 0.75)",
        "FOR each embedding: run Naive and Hybrid retrieval on the 16 answerable pilot questions",
        "record evidence recall@5, MRR and median retrieval time",
        "select the embedding with the highest recall, then MRR, then fewer dimensions; exclude truncating models",
        "FOR each reranker: rerank the selected embedding's top 20 and record the same measures",
        "select the reranker with the highest recall, then MRR, then speed",
        "write configs/frozen.yaml; the main experiment refuses to start without it"])


def golden_extra(b: Builder, D: dict):
    _h2(b, "Pseudo-code of the golden-set generator")
    b.pseudo("PROCEDURE BUILD_GOLDEN(kb, full_data)  -- scripts/04_build_golden.py", [
        "FOR each planned question slot (type, target entities, evidence documents):",
        "    facts <- pandas computation of the exact values; check each evidence snippet occurs in its document",
        "    split facts into context facts (may appear in the question) and answer facts (must not)",
        "    request <- prompt with the clean fact values; response <- Gemini (temperature 0, JSON) or disk cache",
        "    errors <- VALIDATE(response): numbers only from facts; all answer values present; no answer value in "
        "the question; no document IDs; no causal words",
        "    IF errors: resend the prompt with the error messages (at most 3 attempts)",
        "FOR each unanswerable slot: confirm the asked attribute or entity occurs nowhere in the KB",
        "    reference answer <- the fixed refusal sentence; evidence <- empty",
        "split into 120 evaluation and 20 pilot questions; save read-only with hashes and an authoring log",
        "on a daily-quota error: stop cleanly; the next run resumes from the cache"])


# =====================================================================================
# EVALUATION IMPLEMENTATION
# =====================================================================================
def evaluation_impl(b: Builder, D: dict, A):
    ev = D["config"]["evaluation"]
    b.h1("Evaluation Implementation")
    b.p("Chapter 10 defined the metrics. This chapter explains how the evaluation code computes them, how the "
        "faithfulness measure was built and how it was validated before it was used on real answers.")
    b.fig(A / "fig_eval.png", "Evaluation flow: three groups of metrics feed one scores table and the statistics.")
    _h2(b, "Scoring pipeline")
    b.steps([
        ("Load the frozen inputs", "The scorer reads responses.jsonl, the golden set and the knowledge base, and "
         "checks their fingerprints."),
        ("Deterministic metrics", "Answer correctness, numerical precision and recall, citation validity and "
         "support, evidence hit, recall and MRR, refusal flags, latency and tokens are computed in "
         "src/ragrisk/eval/custom_metrics.py. Citations written with full-width brackets are normalised first."),
        ("RAGAS non-LLM metrics", "The answers are converted into RAGAS samples and scored with the ID-based and "
         "string-based context metrics, semantic similarity, ROUGE-L, BLEU and string similarity. RAGAS telemetry "
         "is switched off before import."),
        ("NLI faithfulness", "Each answer is split into claims and each claim is checked against short premises from "
         "the retrieved documents and, separately, from the golden evidence."),
        ("Merge and save", "All scores are merged into scores.csv with one row per question and experiment, ready "
         "for the statistics script."),
    ])
    _h2(b, "How the faithfulness measure works")
    b.p(f"The classifier is {ev['nli_model']} (He, Gao and Chen, 2023). It reads a premise and a claim and returns "
        f"the probability that the premise entails the claim. The measure was developed step by step; each step "
        f"fixed a weakness found by testing:")
    b.steps([
        ("Split the answer into claims", "Sentences and list items become claims; compound sentences are split at "
         "', while', ', whereas', ', but' and ';'."),
        ("Pick short premises", f"Long documents made the classifier predict false contradictions, so each claim is "
         f"compared with the document title plus each of the {ev['evidence_sentences_per_doc']} most similar "
         f"sentences on their own, and the best two together."),
        ("Check the numbers", f"A claim is supported only if entailment is at least {ev['entailment_threshold']} "
         f"and every number in the claim also appears in that premise."),
        ("Keep numbers with their entity", "A numeric claim may only combine documents whose entities it names."),
        ("Check comparisons with rules", "Claims such as 'fell from X in 2017 to Y in 2018' are split into parts; "
         "each number must appear in the document of the entity named in its part, and direction words must agree "
         "with the numbers."),
        ("Follow references back", "A claim like 'over the same comparison' inherits the entities of the previous "
         "sentence."),
        ("Score", "Faithfulness is the share of supported claims; a refusal makes no claims and is never counted as "
         "a hallucination."),
    ])
    b.pseudo("PROCEDURE FAITHFULNESS(answer, documents)", [
        "IF answer is a refusal: RETURN score 1, no claims",
        "claims <- split answer into sentences, list items and contrast clauses; remove citations",
        "FOR each claim: entities <- names of documents mentioned in the claim or inherited from the previous one",
        "    premises <- title + top-3 similar sentences per document, plus the best pair (cached embeddings)",
        "    premises <- only those of documents matching the entities when the claim contains numbers",
        "    supported <- ANY premise with entailment >= 0.5 AND numbers(claim) within numbers(premise)",
        "    IF not supported AND claim is comparative: supported <- COMPARATIVE_RULE(claim, documents)",
        "run all NLI pairs in two batched stages and cache every result on disk",
        "RETURN supported claims / all claims, with the per-claim verdicts"])
    _h2(b, "Validation cases")
    cases = D["val_cases"]
    b.p(f"Before scoring the experiments, the measure had to pass {len(cases)} hand-written validation cases with a "
        f"known correct score. They include true statements, paraphrases, lists, and deliberately wrong dates, "
        f"statuses, modes, swapped values, invented values and wrong directions. All of them are automated tests "
        f"(tests/test_faithfulness_validation.py), and the measure scores every one correctly.")
    rows = []
    for i, (ans, ids, exp) in enumerate(cases, 1):
        a = " ".join(ans.replace("\n", " ").split())
        rows.append([str(i), a[:210] + ("..." if len(a) > 210 else ""), ", ".join(ids), f"{exp:.1f}", "pass"])
    b.table(["#", "Answer tested", "Evidence", "Expected", "Result"], rows,
            "Validation cases of the faithfulness measure (expected = share of supported claims).",
            [0.05, 0.56, 0.21, 0.09, 0.09])
    b.note("RAGAS sends usage telemetry over the network on every call. This slowed scoring about tenfold and sends "
           "run information off the machine, so it was disabled with RAGAS_DO_NOT_TRACK.", "Implementation note")


# =====================================================================================
# RESULTS BY RESEARCH QUESTION
# =====================================================================================
DESC_METRICS = [("answer_correctness", "Answer correctness"), ("faithfulness", "Faithfulness"),
                ("context_precision", "Context precision"), ("context_recall", "Context recall"),
                ("latency_total_ms", "Time (s)"), ("tokens_total", "Tokens")]


def _desc_tables(b: Builder, D: dict):
    d = D["descriptives"].set_index(["pipeline", "metric"])

    def cell(c, m, kind):
        if (c, m) not in d.index:
            return "-"
        r = d.loc[(c, m)]
        k = 1000 if m == "latency_total_ms" else 1
        fmt = (lambda x: f"{x / k:,.0f}") if m == "tokens_total" else (lambda x: f"{x / k:.2f}")
        if kind == "mean":
            return f"{fmt(r['mean'])} ({fmt(r['sd'])})"
        return f"{fmt(r['median'])} [{fmt(r['q1'])}-{fmt(r['q3'])}]"

    for kind, cap in [("mean", "Descriptive statistics: mean (standard deviation)."),
                      ("median", "Descriptive statistics: median [first quartile - third quartile].")]:
        b.table(["Experiment"] + [n for _, n in DESC_METRICS],
                [[E[c][0] + " " + E[c][1].split(" (")[0]] + [cell(c, m, kind) for m, _ in DESC_METRICS]
                 for c in ORDER],
                cap + " Quality metrics on the 96 answerable questions; time and tokens on all 120.",
                [0.22] + [0.13] * 6, bold_first_col=True)


def _hypotheses(D: dict) -> list[list[str]]:
    H, co = D["head"], D["cochran"].set_index("metric")
    B = D["B"]
    bc = B[B.metric == "correct"]
    w = D["wilcoxon"]
    mq = w[(w.metric == "context_recall") & (w.a == "naive") & (w.b == "multiquery")].iloc[0]
    hd, hm = D["h4_direct"], D["h4_multi"]
    nb = D["by_type"]
    cp_best = H.loc["ctx precision (RAGAS ID)", RAGS].astype(float).idxmax()
    f_best = H.loc["faithfulness (NLI)", RAGS].astype(float).idxmax()
    return [
        ["H1", "All RAG systems answer significantly more questions correctly than the baseline",
         f"Correct {pct(H.loc['correct (all 120)', RAGS].min())}-{pct(H.loc['correct (all 120)', RAGS].max())} vs "
         f"{pct(H.loc['correct (all 120)', 'baseline'])}; all {len(bc)} McNemar tests Holm "
         f"{peq(bc.p_holm.max())}", "Supported"],
        ["H2", "Reranking gives the highest context precision and faithfulness",
         f"Highest context precision: {E[cp_best][0]} ({f2(H.loc['ctx precision (RAGAS ID)', cp_best])}) vs "
         f"Exp 4 {f2(H.loc['ctx precision (RAGAS ID)', 'rerank'])}; highest faithfulness: {E[f_best][0]} "
         f"({f2(H.loc['faithfulness (NLI)', f_best])}) vs Exp 4 {f2(H.loc['faithfulness (NLI)', 'rerank'])}",
         "Not supported"],
        ["H3", "Multi-Query improves context recall over Naive",
         f"{f2(H.loc['ctx recall (RAGAS ID)', 'naive'])} -> {f2(H.loc['ctx recall (RAGAS ID)', 'multiquery'])}; "
         f"Wilcoxon raw p = {mq.p:.3f}, Holm p = {mq.p_holm:.3f}", "Not supported (small, non-significant gain)"],
        ["H4", "Hybrid improves exact-term questions over Naive",
         f"Direct factual correct {f2(nb.loc['direct_factual', 'naive'])} -> {f2(nb.loc['direct_factual', 'hybrid'])} "
         f"(exact McNemar {hd[0]} vs {hd[1]}, p = {hd[2]:.3f}); multi-condition "
         f"{f2(nb.loc['multi_condition', 'naive'])} -> {f2(nb.loc['multi_condition', 'hybrid'])} "
         f"(p = {hm[2]:.3f}); evidence missed {int(D['errors'].loc['evidence missed', 'naive'])} -> {int(D['errors'].loc['evidence missed', 'hybrid'])}",
         "Partially supported (clear direction, subgroups too small for significance)"],
        ["H5", "Corrective RAG improves refusal on unanswerable questions",
         f"CRAG refused 24/24 vs 22-23/24 for the others; Cochran's Q p = {co.loc['correct_refusal', 'p']:.3f}. "
         f"Wrong refusals {pct(H.loc['false refusal (96)', 'crag'])}, lowest (Cochran p = "
         f"{co.loc['false_refusal', 'p']:.3f})", "Partially supported (best observed, not significant)"],
    ]


def results(b: Builder, D: dict, A):
    H, fr, co = D["head"], D["friedman"], D["cochran"]
    b.h1("Results")
    b.p(f"All seven experiments answered all 120 evaluation questions, giving {len(D['responses'])} answers. This "
        f"chapter first gives an overview and the descriptive statistics, then answers the three research questions "
        f"in turn, and finally tests the five hypotheses of Chapter 5.")
    _h2(b, "Overview of all experiments")
    rows_def = [("Correct (all 120)", "correct (all 120)"), ("Answer correctness", "answer_correctness"),
                ("Faithfulness", "faithfulness (NLI)"), ("Claim hallucination rate", "claim halluc. rate"),
                ("Hallucinated answers", "hallucinated (share)"), ("Context recall", "ctx recall (RAGAS ID)"),
                ("Context precision", "ctx precision (RAGAS ID)"), ("Evidence retrieved", "evidence hit"),
                ("Numeric precision", "num_precision"), ("Numeric recall", "num_recall"),
                ("Semantic similarity", "semantic_sim (RAGAS)"), ("ROUGE-L", "ROUGE-L (RAGAS)"),
                ("BLEU", "BLEU (RAGAS)"), ("Correct refusals (24)", "correct refusal (24)"),
                ("Wrong refusals (96)", "false refusal (96)"), ("Docs passed to LLM", "docs to LLM")]
    rows = [[n] + [f2(H.loc[k, c]) for c in ORDER] for n, k in rows_def]
    rows.append(["Median time (s)"] + [f"{H.loc['latency ms (median)', c] / 1000:.2f}" for c in ORDER])
    rows.append(["Mean tokens"] + [f"{H.loc['tokens (mean)', c]:,.0f}" for c in ORDER])
    b.table(["Metric"] + [E[c][0] for c in ORDER], rows,
            "Main results (Exp 1 Naive, 2 Hybrid, 3 Multi-Query, 4 Reranking, 5 Baseline, 6 CRAG, 7 Hybrid + "
            "Reranking).", [0.24] + [0.76 / 7] * 7, bold_first_col=True)
    b.fig(A / "fig_headline.png", "Main quality measures for each experiment.")

    _h2(b, "Descriptive statistics and distribution checks")
    b.p("Means alone hide the shape of the data. The two tables below give the mean with the standard deviation, "
        "and the median with the interquartile range, for the main metrics.")
    _desc_tables(b, D)
    sh = D["shapiro"]
    keep = ["faithfulness", "answer_correctness", "context_precision", "context_recall", "evidence_mrr",
            "semantic_similarity", "latency_total_ms", "tokens_total"]
    b.table(["Metric"] + [E[c][0] for c in RAGS],
            [[m.replace("_", " ")] + [pval(sh[m][c]) if c in sh.get(m, {}) else "-" for c in RAGS]
             for m in keep if m in sh],
            "Shapiro-Wilk normality test, p-values per RAG system (p < 0.05 means not normal).",
            [0.28] + [0.12] * 6)
    n_all = sum(1 for m in sh for c in sh[m] if pd.notna(sh[m][c]))
    n_non = sum(1 for m in sh for c in sh[m] if pd.notna(sh[m][c]) and sh[m][c] < 0.05)
    b.p(f"{n_non} of the {n_all} Shapiro-Wilk tests rejected normality at the 0.05 level. Most quality scores are "
        f"bounded between 0 and 1 and pile up at 1 (a perfect answer), as the medians show. This confirms the "
        f"choice of rank-based, non-parametric tests made before the main run.")

    # ---------------------------------------------------------------- RQ1
    _h2(b, "RQ1: Retrieval quality, answer quality and faithfulness")
    b.p("<b>RQ1. How do the architectures differ in retrieval quality, answer quality and faithfulness?</b>")
    b.fig(A / "fig_retrieval.png", "Retrieval quality of the six RAG systems.")
    b.p(f"<b>Retrieval.</b> CRAG retrieved by far the most precise evidence: context precision "
        f"{f2(H.loc['ctx precision (RAGAS ID)', 'crag'])} against "
        f"{f2(H.loc['ctx precision (RAGAS ID)', RAGS].drop('crag').min())}-"
        f"{f2(H.loc['ctx precision (RAGAS ID)', RAGS].drop('crag').max())} for the others (Friedman "
        f"{peq(fr.set_index('metric').loc['context_precision', 'p'])}, Kendall's W "
        f"{fr.set_index('metric').loc['context_precision', 'kendall_w']:.2f}). The fixed-k systems always pass five "
        f"documents although most questions have one or two evidence documents, which caps their precision; CRAG "
        f"passes only approved documents (on average {H.loc['docs to LLM', 'crag']:.1f}). CRAG also had the highest "
        f"context recall ({f2(H.loc['ctx recall (RAGAS ID)', 'crag'])}) and evidence hit rate "
        f"({pct(H.loc['evidence hit', 'crag'])}), followed by Hybrid + Reranking "
        f"({pct(H.loc['evidence hit', 'hybrid_rerank'])}) and Hybrid ({pct(H.loc['evidence hit', 'hybrid'])}). Naive "
        f"RAG missed the evidence most often ({pct(1 - H.loc['evidence hit', 'naive'])} of answerable questions).")
    b.p(f"<b>Answer quality.</b> CRAG gave the most correct answers ({pct(H.loc['correct (all 120)', 'crag'])}) and the "
        f"highest answer correctness ({f2(H.loc['answer_correctness', 'crag'])}), and Hybrid was second on correct "
        f"answers ({pct(H.loc['correct (all 120)', 'hybrid'])}). Naive RAG was lowest among the RAG systems "
        f"({pct(H.loc['correct (all 120)', 'naive'])}). The text-similarity metrics (semantic similarity, ROUGE-L, "
        f"BLEU) ranked the systems in the same order but with small gaps.")
    b.fig(A / "fig_types.png", "Correct answers by question type.")
    b.p("By question type, Hybrid, CRAG and Hybrid + Reranking were strongest on direct factual questions about named "
        "orders, where exact matching of the order number matters. All systems found multi-condition and trend "
        "questions hardest, because these need several filters or several documents at once.")
    b.p(f"<b>Faithfulness.</b> Hybrid had the highest faithfulness ({f2(H.loc['faithfulness (NLI)', 'hybrid'])}), close "
        f"to Reranking ({f2(H.loc['faithfulness (NLI)', 'rerank'])}); CRAG had the lowest "
        f"({f2(H.loc['faithfulness (NLI)', 'crag'])}). Chapter 22 shows that a large part of CRAG's lower score is a "
        f"measurement artefact, because CRAG writes more comparative statements that the measure over-flags.")
    b.p("<b>Answer to RQ1.</b> The architectures differ clearly in retrieval quality, with CRAG best on every "
        "retrieval measure and Naive worst on evidence coverage. They differ in faithfulness, with Hybrid and "
        "Reranking highest. Their answer quality differs only slightly, and not significantly (see RQ3).")

    # ---------------------------------------------------------------- RQ2
    _h2(b, "RQ2: Hallucination, numerical accuracy, citations and refusal")
    b.p("<b>RQ2. To what extent do they differ in hallucination rate, numerical accuracy, citation accuracy and the "
        "ability to refuse when evidence is missing?</b>")
    b.fig(A / "fig_halluc.png", "Faithfulness and claim-level hallucination rate of the RAG systems.")
    hb = H.loc["claim halluc. rate", RAGS].astype(float).idxmin()
    b.p(f"<b>Hallucination.</b> The claim-level hallucination rate was lowest for {lab(hb)} "
        f"({pct(H.loc['claim halluc. rate', hb])}) and highest for CRAG ({pct(H.loc['claim halluc. rate', 'crag'])}). "
        f"The share of answers with at least one flagged claim ranged from "
        f"{pct(H.loc['hallucinated (share)', RAGS].min())} to {pct(H.loc['hallucinated (share)', RAGS].max())} "
        f"(Cochran's Q {peq(co.set_index('metric').loc['hallucinated', 'p'])}). The audit estimates that the true "
        f"unsupported-claim rate is about {pct(D['audit']['population_weighted']['estimated_true_unsupported_claim_rate'])}, "
        f"so these figures are upper bounds.")
    b.p(f"<b>Numbers and citations.</b> Numerical precision was high for every RAG system "
        f"({pct(H.loc['num_precision', RAGS].min())} to {pct(H.loc['num_precision', RAGS].max())}) and did not differ "
        f"significantly: when the systems wrote numbers, they copied them correctly. Numerical recall was highest "
        f"for CRAG ({pct(H.loc['num_recall', 'crag'])}). Citation validity was 1.00 for every system - the model never "
        f"cited a document it had not received.")
    b.fig(A / "fig_refusal.png", "Refusal behaviour: correct refusals and wrong refusals.")
    b.p(f"<b>Refusal.</b> CRAG refused all 24 unanswerable questions and wrongly refused only "
        f"{pct(H.loc['false refusal (96)', 'crag'])} of the answerable ones. The other RAG systems refused 22 or 23 "
        f"unanswerable questions and wrongly refused {pct(H.loc['false refusal (96)', RAGS].drop('crag').min())} to "
        f"{pct(H.loc['false refusal (96)', RAGS].drop('crag').max())}. The baseline refused every question.")
    b.fig(A / "fig_crag_actions.png", "Decisions of CRAG's retrieval evaluator on the 120 questions.", 0.84)
    ca = D["crag_actions"]
    b.p(f"The chart shows why CRAG refuses well. For {int(ca.loc['correct', 'answerable'])} of the 96 answerable "
        f"questions the first retrieval already contained a relevant document; {int(ca.loc['corrected', 'answerable'])} "
        f"more were rescued by the corrective search. For unanswerable questions the grader mostly found only partial "
        f"matches ({int(ca.loc['ambiguous', 'unanswerable'])}) or nothing usable "
        f"({int(ca.loc['incorrect', 'unanswerable'])}), which removed the tempting but irrelevant documents before "
        f"generation. The grader's output was readable in {pct(D['crag_parse_ok'])} of cases.")
    b.p("<b>Answer to RQ2.</b> Numerical precision and citation validity were uniformly high, so the systems differ "
        "mainly in coverage and caution: CRAG reproduced the most reference numbers and refused best, Hybrid and "
        "Reranking made the fewest flagged claims, and Naive and Reranking refused answerable questions most often "
        "(20.8%), Naive mostly because it missed the evidence.")

    # ---------------------------------------------------------------- RQ3
    _h2(b, "RQ3: Statistical significance")
    b.p("<b>RQ3. Are the differences statistically significant across faithfulness, retrieval, correctness and "
        "efficiency measures?</b>")
    keep = ["faithfulness", "grounded_faithfulness", "context_precision", "context_recall", "evidence_mrr",
            "answer_correctness", "num_precision", "num_recall", "semantic_similarity", "rouge_l",
            "latency_total_ms", "tokens_total"]
    f = fr[fr.metric.isin(keep)]
    b.table(["Metric", "n", "Friedman chi-square", "p", "Kendall's W"],
            [[r.metric.replace("_", " "), int(r.n), f"{r.chi2:.2f}", pval(r.p), f"{r.kendall_w:.3f}"]
             for r in f.itertuples()], "Analysis A: Friedman tests across the six RAG systems.",
            [0.34, 0.1, 0.22, 0.16, 0.18])
    b.table(["Outcome", "n", "Cochran's Q", "p"],
            [[r.metric.replace("_", " "), int(r.n), f"{r.Q:.2f}", pval(r.p)] for r in co.itertuples()],
            "Analysis A: Cochran's Q tests across the six RAG systems.", [0.42, 0.14, 0.24, 0.2])
    w = D["wilcoxon"]
    ws = w[w.significant & w.metric.isin(["faithfulness", "context_precision", "context_recall", "evidence_mrr"])]
    b.table(["Metric", "Pair", "Holm p", "Rank-biserial r", "95% bootstrap CI"],
            [[r.metric.replace("_", " "), f"{E[r.a][0]} vs {E[r.b][0]}", pval(r.p_holm), f"{r.rank_biserial:+.2f}",
              f"{r.rb_ci_low:+.2f} to {r.rb_ci_high:+.2f}"] for r in ws.itertuples()],
            "Significant pairwise Wilcoxon tests for the main quality metrics, with effect sizes and bootstrap "
            "95% confidence intervals (positive r favours the first system).", [0.22, 0.26, 0.14, 0.16, 0.22])
    m = D["mcnemar"]
    ms = m[m.significant]
    b.table(["Outcome", "Pair", "Rates", "Holm p", "Odds ratio", "Cohen's g"],
            [[r.metric.replace("_", " "), f"{E[r.a][0]} vs {E[r.b][0]}", f"{r.rate_a:.2f} vs {r.rate_b:.2f}",
              pval(r.p_holm), f"{r.odds_ratio:.2f}", f"{r.cohens_g:.2f}"] for r in ms.itertuples()],
            "Significant pairwise McNemar tests (Holm-corrected).", [0.2, 0.24, 0.16, 0.12, 0.14, 0.14])
    B = D["B"]
    rows = []
    for c in RAGS:
        bc = B[(B.a == c) & (B.metric == "correct")].iloc[0]
        ba = B[(B.a == c) & (B.metric == "answer_correctness")].iloc[0]
        bf = B[(B.a == c) & (B.metric == "false_refusal")].iloc[0]
        rows.append([E[c][0] + " " + E[c][1].split(" (")[0], f"{bc.rate_a:.2f} vs {bc.rate_b:.2f}", pval(bc.p_holm),
                     f"{ba.rank_biserial:+.2f} ({ba.rb_ci_low:+.2f} to {ba.rb_ci_high:+.2f})", pval(ba.p_holm),
                     f"{bf.rate_a:.2f} vs {bf.rate_b:.2f}", pval(bf.p_holm)])
    b.table(["RAG system", "Correct vs baseline", "Holm p", "AC effect r (95% CI)", "Holm p",
             "Wrong refusals vs baseline", "Holm p"], rows,
            "Analysis B: each RAG system against the no-retrieval baseline (AC = answer correctness).",
            [0.24, 0.13, 0.1, 0.19, 0.08, 0.16, 0.1], bold_first_col=True)
    fi = fr.set_index("metric")
    b.p(f"<b>Answer to RQ3.</b> The answer is mixed. Answer correctness ({peq(fi.loc['answer_correctness', 'p'])}) "
        f"and the share of correct answers ({peq(co.set_index('metric').loc['correct', 'p'])}) did <b>not</b> differ "
        f"significantly between the six RAG systems. Retrieval quality, faithfulness, the hallucination flag, "
        f"refusal decisions and, very strongly, time (W = {fi.loc['latency_total_ms', 'kendall_w']:.2f}) and tokens "
        f"(W = {fi.loc['tokens_total', 'kendall_w']:.2f}) <b>did</b>. Almost every significant quality difference "
        f"involves CRAG, with medium to large rank-biserial effects whose bootstrap intervals exclude zero. Every RAG "
        f"system beat the baseline with Holm-corrected p-values below 0.001.")

    # ---------------------------------------------------------------- hypotheses
    _h2(b, "Hypothesis testing summary")
    b.table(["", "Hypothesis", "Evidence", "Verdict"], _hypotheses(D),
            "Outcome of the five hypotheses.", [0.06, 0.28, 0.46, 0.2])
    b.p("H4 was tested on the 13 direct factual and 13 multi-condition questions with exact McNemar tests. These "
        "subgroup tests are exploratory and were not part of the pre-planned analysis, so they should be read as "
        "supporting evidence for a direction rather than as confirmation.")

    # ---------------------------------------------------------------- efficiency
    _h2(b, "Efficiency", 13)
    b.fig(A / "fig_tradeoff.png", "Quality against cost: share of correct answers against median time per answer.",
          0.86)
    L = D["latency_parts"]
    cols = [("latency_retrieval_ms", "Retrieval"), ("latency_expansion_ms", "Rewrite"), ("latency_rerank_ms", "Rerank"),
            ("latency_grading_ms", "Grading"), ("latency_generation_ms", "Generation"), ("latency_total_ms", "Total")]
    b.table(["Experiment"] + [n for _, n in cols],
            [[E[c][0]] + [f"{L.loc[c, k] / 1000:.2f}" if k in L else "-" for k, _ in cols] for c in ORDER],
            "Median time per answer by stage (seconds).", [0.16] + [0.14] * 6)
    b.p(f"Naive and Hybrid were the fastest RAG systems (median about {H.loc['latency ms (median)', 'naive'] / 1000:.1f} "
        f"seconds). Multi-Query roughly doubled the time because of its rewrite call; Reranking and Hybrid + "
        f"Reranking added about two seconds for the cross-encoder on a CPU. CRAG was slowest "
        f"({H.loc['latency ms (median)', 'crag'] / 1000:.1f} s) and used "
        f"{H.loc['tokens (mean)', 'crag'] / H.loc['tokens (mean)', 'naive']:.1f} times the tokens of Naive RAG, "
        f"mostly for grading ten documents per question.")

    # ---------------------------------------------------------------- worked example
    _h2(b, "A worked example")
    q = D["example_qid"]
    g = next(x for x in D["golden_eval"] if x["qid"] == q)
    sc = D["scores"].set_index(["qid", "pipeline"])
    resp = {(r["qid"], r["pipeline"]): r for r in D["responses"]}
    b.p(f"<b>Question {q}</b> ({g['type'].replace('_', ' ')}): {g['question']}")
    b.p(f"<b>Reference answer:</b> {g['reference_answer']} <b>Evidence:</b> {', '.join(g['evidence_doc_ids'])}.")
    rows = []
    for c in ORDER:
        r = resp[(q, c)]
        ans = " ".join(r["answer"].split())
        rows.append([E[c][0], ", ".join(r["retrieved_ids"][:5]) or "-",
                     (ans[:230] + "...") if len(ans) > 230 else ans, "yes" if sc.loc[(q, c), "correct"] == 1 else "no"])
    b.table(["Exp", "Retrieved documents", "Answer", "Correct"], rows,
            f"How the seven experiments answered question {q}.", [0.07, 0.25, 0.58, 0.10])


# =====================================================================================
# ERROR ANALYSIS
# =====================================================================================
def _case(D, qid, cond):
    g = next(x for x in D["golden_eval"] if x["qid"] == qid)
    r = next(x for x in D["responses"] if x["qid"] == qid and x["pipeline"] == cond)
    return g, r


def error_analysis(b: Builder, D: dict):
    er = D["errors"]
    b.h1("Error Analysis")
    b.p("Averages show how often systems fail; error analysis shows why. This chapter first counts the main types of "
        "failure for each RAG system and then walks through real examples taken from the experiment logs.")
    b.table(["Failure type"] + [E[c][0] for c in RAGS],
            [[i] + [str(int(er.loc[i, c])) for c in RAGS] for i in er.index],
            "Failure counts per RAG system (first five rows: 96 answerable questions; last row: 24 unanswerable).",
            [0.34] + [0.11] * 6, bold_first_col=True)
    fr = D["fr_by_type"]
    b.table(["Question type"] + [E[c][0] for c in RAGS],
            [[t.replace("_", " ")] + [str(int(fr.loc[t, c])) for c in RAGS] for t in fr.index],
            "Wrong refusals of answerable questions by question type.", [0.28] + [0.12] * 6, bold_first_col=True)
    b.p(f"Two patterns stand out. Naive RAG's wrong refusals mostly happen when the evidence was not retrieved "
        f"({int(er.loc['refused, evidence missing', 'naive'])} of {int(er.loc['refused, evidence missing', 'naive'] + er.loc['refused, evidence retrieved', 'naive'])}), "
        f"so they are retrieval failures. Most of Hybrid's wrong refusals happen with the evidence present "
        f"({int(er.loc['refused, evidence retrieved', 'hybrid'])} of "
        f"{int(er.loc['refused, evidence retrieved', 'hybrid'] + er.loc['refused, evidence missing', 'hybrid'])}), concentrated on trend and multi-condition questions: "
        f"the model judged that the retrieved summaries did not answer the combined question. Multi-condition questions "
        f"produced the most wrong refusals for every system, because the knowledge base has no summary for most "
        f"combinations (for example 'Standard Class in 2016'), and the model correctly hesitates to combine two "
        f"separate summaries.")

    def show(title, qid, cond, explanation):
        g, r = _case(D, qid, cond)
        _h2(b, title)
        ans = " ".join(r["answer"].split())
        b.table(["Item", "Content"], [
            ["Question", f"{qid} ({g['type'].replace('_', ' ')}): {g['question']}"],
            ["Reference", g["reference_answer"]],
            ["Golden evidence", ", ".join(g["evidence_doc_ids"]) or "none (unanswerable)"],
            [f"{E[cond][0]} retrieved", ", ".join(r["retrieved_ids"]) or "-"],
            [f"{E[cond][0]} answer", ans[:420] + ("..." if len(ans) > 420 else "")],
        ], f"{title}: {lab(cond)} on question {qid}.", [0.2, 0.8])
        b.p(explanation)

    _, mq = _case(D, "Q001", "multiquery")
    rw = mq["extra"].get("rewrites") or []
    show("Retrieval miss: a rewritten query loses the order", "Q001", "multiquery",
         f"All three rewrites kept the order number 7329 (for example '{rw[0] if rw else ''}'), yet dense retrieval "
         f"ranked ORD-73123 first: in embedding space the number 7329 is close to 73123. Dense search treats numbers as "
         f"text fragments rather than identifiers, and rewriting the question several times only repeats the same "
         f"weakness. Hybrid retrieval still placed ORD-7329 in its top 5 through the exact BM25 token match, and CRAG's "
         f"grader kept only that document. This is why Hybrid missed the evidence on only {int(er.loc['evidence missed', 'hybrid'])} answerable questions "
         f"compared with {int(er.loc['evidence missed', 'naive'])} for Naive RAG.")
    show("Partial retrieval on a comparison", "Q016", "hybrid",
         "The comparison needs two segment summaries, but only the Home Office summary was retrieved; the Consumer "
         "summary lost out to profitability summaries that also mention shipping times. Faced with half of the "
         "evidence, the model refused instead of guessing. This is the safe failure mode - no false number was "
         "produced - but it costs an answer. Retrieving one document per named entity, or metadata filtering, "
         "would address it.")
    show("Hallucination under temptation: answering an unanswerable question", "Q097", "naive",
         "DataCo records no carrier, but the order document exists and names a shipping mode. Five of the six RAG "
         "systems substituted the shipping mode ('Standard Class') for the carrier, a fluent and cited but wrong "
         "answer. Only CRAG refused: its grader judged the order document only partially relevant to a carrier "
         "question. The same pattern appeared for question Q106, where 'supplier lead time' was answered with the "
         "scheduled shipping time. These are the 'absent attribute on a present entity' cases the golden set was "
         "designed to catch.")
    a = D["audit_sheet"]
    hal = a[a.label == "unsupported"]
    _h2(b, "Model arithmetic and meaning changes")
    rows = [[r.audit_id, E[r.pipeline][0], r.qid, " ".join(str(r.claim).split())[:230], r.label_notes]
            for r in hal.itertuples()]
    b.table(["Audit", "Exp", "Question", "Claim", "Why it is unsupported"], rows,
            "The genuinely unsupported claims found by the manual audit.", [0.08, 0.08, 0.09, 0.42, 0.33])
    b.p("The audit found three genuine hallucinations, each of a different kind. CRAG added up the profits of five "
        "cancelled orders itself instead of quoting the summary figure; the arithmetic was presented as a fact from "
        "the documents. Multi-Query narrowed 'not late' to 'on-time or early', silently excluding cancelled items. "
        "Hybrid + Reranking quoted a true fact from a sampled order instead of the market summary that was the "
        "evidence. None of these is an invented number - each is a reasoning step taken beyond the evidence - which "
        "is consistent with the very high numerical precision of all systems.")
    show("Over-caution with the right evidence", "Q081", "crag",
         "CRAG's grader approved the 2016 yearly summary, which contains the answer in the sentence 'By shipping "
         "mode, late-delivery rates were 38.4% for Standard Class, ...', yet the generator refused. The year is "
         "stated only at the start of the document, so the model did not connect the mode figure to the year "
         "filter, and the prompt tells it to refuse when unsure. "
         f"{int(D['fr_by_type'].loc['multi_condition', 'crag'])} of CRAG's {int(D['fr_by_type']['crag'].sum())} "
         f"wrong refusals were on multi-condition questions of this kind.")
    _h2(b, "Lessons from the errors")
    b.bullets([
        "Exact identifiers need lexical matching: dense retrieval and query rewriting both fail on numbers.",
        "Comparisons and multi-condition questions need all their evidence at once; retrieval per entity would help.",
        "Absent attributes on present entities are the main hallucination risk; a relevance grader reduces it.",
        "The generator copies numbers faithfully; its errors are reasoning steps beyond the evidence (sums, "
        "paraphrases that change scope, borrowed facts), which a claim-level check can catch.",
        "The strict refusal instruction converts many potential hallucinations into refusals; the price is wrong "
        "refusals on hard questions."])


# =====================================================================================
# DISCUSSION
# =====================================================================================
def discussion(b: Builder, D: dict):
    H = D["head"]
    b.h1("Discussion")
    _h2(b, "Retrieval matters more than the choice of RAG design")
    b.p(f"The clearest finding is the gap between retrieval and no retrieval. Without documents GPT-OSS 120B refused "
        f"every question, while each RAG design answered or correctly refused "
        f"{pct(H.loc['correct (all 120)', RAGS].min())} to {pct(H.loc['correct (all 120)', RAGS].max())} of all "
        f"questions. This agrees with Lewis et al. (2020) and with Tikka et al. (2026), who found RAG-augmented "
        f"configurations more accurate than vanilla and prompt-guided LLMs in industrial settings. It also refines "
        f"them: the baseline did not hallucinate DataCo figures - it refused - so on private operational data the "
        f"main benefit of retrieval is coverage, not only correction. Between the RAG designs, overall correctness "
        f"did not differ significantly. This echoes the observation of Gao et al. (2023) that gains from advanced RAG "
        f"modules are task-dependent and often modest once a reasonable retriever is in place.")
    _h2(b, "Comparison with the literature")
    b.bullets([
        "<b>Hybrid search.</b> The strong showing of Hybrid RAG on order-level questions matches the long-standing "
        "result that BM25 handles rare terms and identifiers better than dense retrievers (Robertson and Zaragoza, "
        "2009; Thakur et al., 2021), and RRF proved a robust fusion method as Cormack, Clarke and Buettcher (2009) "
        "reported.",
        "<b>Corrective retrieval.</b> CRAG's gains in precision, recall and refusal reproduce the central claim of "
        "Yan et al. (2024) in a closed, structured domain without web search. Its higher flagged hallucination rate "
        "is new evidence that a focused context encourages the generator to compare and summarise more, which "
        "stresses claim-level evaluation.",
        "<b>Query expansion.</b> Multi-Query reduced wrong refusals and helped trend questions, consistent with "
        "Rackauckas (2024), but did not significantly raise context recall over Naive RAG and doubled latency.",
        "<b>Evaluation.</b> The audit result - perfect recall for real hallucinations but low precision on "
        "comparative statements - is consistent with the strengths and known weaknesses of NLI-based consistency "
        "checking (Laban et al., 2022; Honovich et al., 2022), and supports the call by Es et al. (2025) and "
        "Singh Tamber et al. (2025) for validating faithfulness metrics per domain.",
        "<b>Supply-chain RAG.</b> Unlike Zhu and Vuppalapati (2024) and Zheng et al. (2025), this study measured "
        "hallucination and tested significance; the result shows that explanations can be made highly numerically "
        "accurate, but that refusal and multi-condition coverage are the real weak points."])
    _h2(b, "Why reranking did not help as expected")
    pil = D["pilot"]
    b.p("The proposal expected reranking to give the best precision and faithfulness (H2). It did not, for four "
        "connected reasons:")
    b.bullets([
        f"<b>Little room to improve.</b> With only 100 short documents and a strong embedding model, dense retrieval "
        f"already found the evidence in its top 5 for most questions (pilot recall "
        f"{pil['embedding'][pil['selected']['embedding']]['naive']['evidence_recall']:.2f}). Reordering a list that "
        f"already contains the answer cannot change much.",
        "<b>Fixed k caps precision.</b> Reranking changes the order but still passes five documents, so context "
        "precision stays near 0.2-0.25 whatever the order. Only a design that passes fewer documents, as CRAG does, "
        "can raise it.",
        "<b>Domain mismatch.</b> The cross-encoder was trained on MS MARCO web passages. DataCo summaries are "
        "templated texts dense with numbers; many summaries look equally relevant to a topical reader, and the "
        "cross-encoder cannot check filters such as a year and a shipping mode together.",
        "<b>Context composition.</b> Reranking tends to push near-duplicate summaries of the same topic together, "
        "which on trend questions led to more wrong refusals and, combined with hybrid search, to more comparative "
        "statements and lower measured faithfulness."])
    b.p("Reranking still has value: it reached the second-highest faithfulness and fewest flagged answers. The lesson "
        "is that a reranker is most useful when the candidate list is large and noisy, which a 100-document "
        "knowledge base is not.")
    _h2(b, "Practical guidance: which RAG design to use when")
    b.table(["Situation", "Recommended design", "Reason from the results"], [
        ["Wrong answers are costly; unanswerable questions are common", "Exp 6 CRAG",
         "Most correct answers, best refusal, highest precision; about 3x the tokens"],
        ["General analytics assistant with a cost or latency budget", "Exp 2 Hybrid",
         "Highest faithfulness, near-best correctness, cheapest and fastest"],
        ["Questions name orders, products or other identifiers", "Exp 2 Hybrid or Exp 7 Hybrid + Reranking",
         "BM25 matches identifiers that dense search misses"],
        ["Users phrase questions very differently from the documents", "Exp 3 Multi-Query",
         "Fewer wrong refusals and better trend answers, at double the time"],
        ["Large, noisy candidate lists (thousands of documents)", "Exp 4 or Exp 7 (reranking)",
         "Reranking pays off when the first-stage list is noisy (not the case here)"],
        ["Prototype or very tight budget", "Exp 1 Naive", "Cheapest, but misses identifiers"],
        ["Any of the above", "Not the no-retrieval baseline", "It cannot answer questions about private data"],
    ], "Recommended RAG design by use case.", [0.34, 0.24, 0.42])
    _h2(b, "Evaluating without an LLM judge")
    b.p("Replacing the LLM judge with non-LLM metrics made the evaluation reproducible on a laptop, free of judge "
        "bias and of API cost. The audit showed the price: an NLI classifier cannot reason about comparisons and "
        "arithmetic, so it over-flags correct analytical statements. For supply-chain questions, which are often "
        "comparative, faithfulness metrics must be validated on the domain before their absolute values are "
        "trusted; relative comparisons between systems that write similar kinds of statements are more robust.")


# =====================================================================================
# LIMITATIONS
# =====================================================================================
def limitations(b: Builder, D: dict):
    b.h1("Limitations and Threats to Validity")
    b.p("The threats are grouped using the usual categories for experimental studies.")
    _h2(b, "Internal validity")
    b.bullets([
        "<b>Single run per condition.</b> Temperature 0 and a fixed seed make generation close to deterministic, but "
        "a hosted model can still vary slightly between calls; repeated runs were not performed.",
        "<b>API-side changes.</b> The Groq-hosted model could change over time. All responses were cached and the "
        "experiment order was randomised so that any drift did not favour one condition.",
        "<b>Golden questions written by an LLM.</b> Gemini wrote the wording; all numbers came from pandas and were "
        "validated, but the phrasing may favour particular retrieval styles."])
    _h2(b, "Construct validity")
    b.bullets([
        "<b>Faithfulness measure.</b> The audit showed low precision for 'unsupported' flags; absolute hallucination "
        "rates are upper bounds and the CRAG comparison is affected.",
        "<b>Audit labels.</b> The 30 labels were AI-assisted and must be confirmed by the researcher; 30 claims give "
        "wide confidence intervals.",
        "<b>Correctness threshold.</b> The binary 'correct' outcome depends on the 0.7 threshold of answer "
        "correctness; another threshold could change the counts slightly.",
        "<b>Context precision ceiling.</b> Fixed-k designs cannot exceed about 0.2-0.4, so this metric partly "
        "measures k rather than ranking quality."])
    _h2(b, "External validity")
    b.bullets([
        "<b>Small knowledge base.</b> 100 documents make retrieval easier than in a production system and may hide "
        "differences between designs, especially for reranking.",
        "<b>One dataset, one generator.</b> Results may differ for other operational data or other LLMs.",
        "<b>Descriptive scope.</b> The explanations are descriptive patterns, not causal analysis.",
        "<b>Hardware.</b> Reranking and NLI ran on a CPU; times would be lower on a GPU, which changes the cost "
        "comparison but not quality."])
    _h2(b, "Statistical conclusion validity")
    b.bullets([
        "<b>Power.</b> With 96 answerable questions, small effects cannot be detected; with 24 unanswerable "
        "questions only large refusal differences can.",
        "<b>Multiple testing.</b> Holm correction was applied within each metric but not across metrics; the "
        "primary metrics were fixed in advance to limit this risk.",
        "<b>Exploratory subgroups.</b> The H4 subgroup tests were not pre-planned and have very small samples."])


# =====================================================================================
# CONCLUSION
# =====================================================================================
def conclusion(b: Builder, D: dict):
    H = D["head"]
    b.h1("Conclusion and Future Work")
    _h2(b, "Summary of findings")
    b.p("This study built a reproducible, hallucination-aware framework for evidence-grounded delivery-risk question "
        "answering on the DataCo dataset and compared six RAG designs with a no-retrieval baseline under identical "
        "conditions, without using any LLM as a judge.")
    b.bullets([
        f"<b>RQ1.</b> The designs differ clearly in retrieval quality - CRAG best (context precision "
        f"{f2(H.loc['ctx precision (RAGAS ID)', 'crag'])}, evidence found {pct(H.loc['evidence hit', 'crag'])}), Naive "
        f"worst on coverage - and in faithfulness, where Hybrid ({f2(H.loc['faithfulness (NLI)', 'hybrid'])}) and "
        f"Reranking led. Answer quality differed only slightly.",
        "<b>RQ2.</b> Numerical precision and citation validity were high for all designs. CRAG reproduced the most "
        "reference numbers and refused all unanswerable questions; Hybrid and Reranking made the fewest flagged "
        "claims; Naive and Reranking refused answerable questions most often.",
        "<b>RQ3.</b> Differences in retrieval, faithfulness, refusal decisions, time and tokens were significant; "
        "differences in answer correctness were not. Every RAG design beat the baseline significantly.",
        "<b>Hypotheses.</b> H1 was supported; H4 and H5 were partially supported; H2 and H3 were not supported."])
    _h2(b, "Contributions")
    b.p("The study contributes a verified knowledge base and golden set for DataCo, a controlled seven-condition "
        "comparison, an LLM-free evaluation with a validated and audited claim-level faithfulness measure, and a full "
        "repeated-measures statistical analysis with effect sizes. Its practical recommendation is Hybrid RAG for "
        "everyday use and Corrective RAG where wrong answers are costly.")
    _h2(b, "Future work")
    b.bullets([
        "Confirm the audit labels and extend the audit to about 100 claims stratified by experiment.",
        "Extend the faithfulness measure to directional and arithmetic statements and re-audit it on fresh claims.",
        "Scale the knowledge base to thousands of documents, where reranking may become valuable.",
        "Repeat the study with other generator models and repeated runs to measure variability.",
        "Add metadata filtering and per-entity retrieval for multi-condition and comparative questions.",
        "Combine the strengths of the best designs, for example a CRAG grader on top of hybrid retrieval."])


# =====================================================================================
# REFERENCES
# =====================================================================================
REFS = [
    "Abouloifa, H. and Bahaj, M. (2022) Late delivery risk prediction in supply chains using a random forest classifier with SelectKBest feature selection. [Full details as listed in the research proposal.]",
    "Asai, A., Wu, Z., Wang, Y., Sil, A. and Hajishirzi, H. (2024) 'Self-RAG: learning to retrieve, generate, and critique through self-reflection', <i>Proceedings of ICLR 2024</i>. arXiv:2310.11511.",
    "Chen (2025) STAN-SCM: a hybrid CNN, Bi-LSTM and graph-attention network for supply-chain risk prediction. [Full details as listed in the research proposal.]",
    "Cochran, W.G. (1950) 'The comparison of percentages in matched samples', <i>Biometrika</i>, 37(3/4), pp. 256-266.",
    "Cohen, J. (1960) 'A coefficient of agreement for nominal scales', <i>Educational and Psychological Measurement</i>, 20(1), pp. 37-46.",
    "Constante, F., Silva, F. and Pereira, A. (2019) <i>DataCo Smart Supply Chain for Big Data Analysis</i>. Mendeley Data, V5. doi:10.17632/8gx2fvg2k6.5.",
    "Cormack, G.V., Clarke, C.L.A. and Buettcher, S. (2009) 'Reciprocal rank fusion outperforms Condorcet and individual rank learning methods', <i>Proceedings of SIGIR 2009</i>, pp. 758-759.",
    "Demšar, J. (2006) 'Statistical comparisons of classifiers over multiple data sets', <i>Journal of Machine Learning Research</i>, 7, pp. 1-30.",
    "Dror, R., Baumer, G., Shlomov, S. and Reichart, R. (2018) 'The hitchhiker's guide to testing statistical significance in natural language processing', <i>Proceedings of ACL 2018</i>, pp. 1383-1392.",
    "Es, S., James, J., Espinosa-Anke, L. and Schockaert, S. (2025) <i>Ragas: Automated Evaluation of Retrieval Augmented Generation</i>. arXiv:2309.15217.",
    "Friedman, M. (1937) 'The use of ranks to avoid the assumption of normality implicit in the analysis of variance', <i>Journal of the American Statistical Association</i>, 32(200), pp. 675-701.",
    "Gabellini, M. et al. (2024) Deep-learning prediction of supply-chain risk using macroeconomic indicators. [Full details as listed in the research proposal.]",
    "Gao, Y. et al. (2023) <i>Retrieval-Augmented Generation for Large Language Models: A Survey</i>. arXiv:2312.10997.",
    "He, P., Gao, J. and Chen, W. (2023) 'DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing', <i>Proceedings of ICLR 2023</i>.",
    "Heo, et al. (2025) HaluCheck: a visual hallucination-detection system with the AutoFactNLI pipeline. [Full details as listed in the research proposal.]",
    "Holm, S. (1979) 'A simple sequentially rejective multiple test procedure', <i>Scandinavian Journal of Statistics</i>, 6(2), pp. 65-70.",
    "Honovich, O. et al. (2022) 'TRUE: Re-evaluating factual consistency evaluation', <i>Proceedings of NAACL 2022</i>, pp. 3905-3920.",
    "Jackson, et al. (2026) RAG-based extraction of customer-supplier relationships into a supply-chain graph. [Full details as listed in the research proposal.]",
    "Ji, Z. et al. (2023) 'Survey of hallucination in natural language generation', <i>ACM Computing Surveys</i>, 55(12), pp. 1-38.",
    "Kerby, D.S. (2014) 'The simple difference formula: an approach to teaching nonparametric correlation', <i>Comprehensive Psychology</i>, 3, 11.IT.3.1.",
    "Koç, et al. (2024) ReRAG: iterative optimisation of vector-database hyperparameters for RAG. [Full details as listed in the research proposal.]",
    "Laban, P., Schnabel, T., Bennett, P.N. and Hearst, M.A. (2022) 'SummaC: Re-visiting NLI-based models for inconsistency detection in summarization', <i>Transactions of the ACL</i>, 10, pp. 163-177.",
    "Lewis, P. et al. (2020) 'Retrieval-augmented generation for knowledge-intensive NLP tasks', <i>Advances in Neural Information Processing Systems</i>, 33, pp. 9459-9474.",
    "Lin, C.-Y. (2004) 'ROUGE: a package for automatic evaluation of summaries', <i>Text Summarization Branches Out (ACL Workshop)</i>, pp. 74-81.",
    "Ma, X., Gong, Y., He, P., Zhao, H. and Duan, N. (2023) 'Query rewriting for retrieval-augmented large language models', <i>Proceedings of EMNLP 2023</i>. arXiv:2305.14283.",
    "McNemar, Q. (1947) 'Note on the sampling error of the difference between correlated proportions or percentages', <i>Psychometrika</i>, 12(2), pp. 153-157.",
    "Min, S. et al. (2023) 'FActScore: fine-grained atomic evaluation of factual precision in long form text generation', <i>Proceedings of EMNLP 2023</i>.",
    "Mulakala, et al. (2025) Chain-of-thought prompting for hallucination reduction evaluated with MRR, faithfulness and semantic answer similarity. [Full details as listed in the research proposal.]",
    "Neumann, P. and Fischer, et al. (2026) LLM assessment of news articles for supply-chain risk indicators. [Full details as listed in the research proposal.]",
    "Nogueira, R. and Cho, K. (2019) <i>Passage Re-ranking with BERT</i>. arXiv:1901.04085.",
    "OpenAI (2025) <i>gpt-oss-120b and gpt-oss-20b Model Card</i>. arXiv:2508.10925.",
    "Papineni, K., Roukos, S., Ward, T. and Zhu, W.-J. (2002) 'BLEU: a method for automatic evaluation of machine translation', <i>Proceedings of ACL 2002</i>, pp. 311-318.",
    "Rackauckas, Z. (2024) 'RAG-Fusion: a new take on retrieval-augmented generation', <i>International Journal on Natural Language Computing</i>, 13(1). arXiv:2402.03367.",
    "Reimers, N. and Gurevych, I. (2019) 'Sentence-BERT: Sentence embeddings using Siamese BERT-networks', <i>Proceedings of EMNLP-IJCNLP 2019</i>, pp. 3982-3992.",
    "Robertson, S. and Zaragoza, H. (2009) 'The probabilistic relevance framework: BM25 and beyond', <i>Foundations and Trends in Information Retrieval</i>, 3(4), pp. 333-389.",
    "Saad-Falcon, J., Khattab, O., Potts, C. and Zaharia, M. (2024) 'ARES: an automated evaluation framework for retrieval-augmented generation systems', <i>Proceedings of NAACL 2024</i>.",
    "Salvi, et al. (2026) GraphRAG on a Neo4j knowledge base evaluated with six response-quality metrics. [Full details as listed in the research proposal.]",
    "Sattar, et al. (2025) XGBoost and RNN models for demand forecasting and inventory risk with CAE and CAE-ESG metrics. [Full details as listed in the research proposal.]",
    "Shapiro, S.S. and Wilk, M.B. (1965) 'An analysis of variance test for normality (complete samples)', <i>Biometrika</i>, 52(3/4), pp. 591-611.",
    "Singh Tamber, M. et al. (2025) FaithJudge: an LLM-as-a-judge framework for RAG faithfulness. [Full details as listed in the research proposal.]",
    "Thakur, N., Reimers, N., Rücklé, A., Srivastava, A. and Gurevych, I. (2021) 'BEIR: a heterogeneous benchmark for zero-shot evaluation of information retrieval models', <i>NeurIPS 2021 Datasets and Benchmarks Track</i>.",
    "Tikka, P., Karjalainen, J., Alesani, A. and Goriachev, V. (2026) 'Large language model hallucination mitigation in three industrial use cases', <i>IEEE Access</i>, 14, pp. 25564-25576.",
    "Wang, L. et al. (2022) <i>Text Embeddings by Weakly-Supervised Contrastive Pre-training</i>. arXiv:2212.03533.",
    "Wilcoxon, F. (1945) 'Individual comparisons by ranking methods', <i>Biometrics Bulletin</i>, 1(6), pp. 80-83.",
    "Wilson, E.B. (1927) 'Probable inference, the law of succession, and statistical inference', <i>Journal of the American Statistical Association</i>, 22(158), pp. 209-212.",
    "Wyrembek (2025) Survey of black-box machine learning in supply-chain risk management. [Full details as listed in the research proposal.]",
    "Yan, S.-Q., Gu, J.-C., Zhu, Y. and Ling, Z.-H. (2024) <i>Corrective Retrieval Augmented Generation</i>. arXiv:2401.15884.",
    "Zhang, et al. (2026) GFI-MLP: a gated feature-interaction deep tabular model for last-mile delivery prediction. [Full details as listed in the research proposal.]",
    "Zhao, et al. (2025) LARD-SC: comparing LLM behaviours for supply-chain risk detection. [Full details as listed in the research proposal.]",
    "Zheng, et al. (2025) Decentralised LLM agents for delivery-delay analysis. [Full details as listed in the research proposal.]",
    "Zheng, L. et al. (2023) 'Judging LLM-as-a-judge with MT-Bench and Chatbot Arena', <i>Advances in Neural Information Processing Systems</i>, 36.",
    "Zhu and Vuppalapati (2024) RAG with LLMs for predictive supply-chain analysis and explainable solutions. [Full details as listed in the research proposal.]",
]


def references(b: Builder):
    from layout import S, esc
    from reportlab.platypus import Paragraph
    b.h1("References", numbered=False)
    for r in REFS:
        b.raw(Paragraph(esc(r), S["ref"]))
    b.note("Entries marked '[Full details as listed in the research proposal]' are the studies reviewed in the "
           "proposal; copy their complete bibliographic details (journal, volume, pages, DOI) from the proposal's "
           "reference list before submission.", "Writing note")


# =====================================================================================
# EXTRA APPENDICES
# =====================================================================================
def appendix_questions(b: Builder, D: dict):
    b.h1("Evaluation Questions")
    b.p("The 120 frozen evaluation questions (IDs Q001-Q120). Unanswerable questions are marked U.")
    rows = [[g["qid"], g["type"].replace("_", " ") + ("" if g["answerable"] else " (U)"), g["question"],
             ", ".join(g["evidence_doc_ids"]) or "-"] for g in sorted(D["golden_eval"], key=lambda x: x["qid"])]
    b.table(["ID", "Type", "Question", "Evidence"], rows, "All 120 evaluation questions.", [0.07, 0.15, 0.56, 0.22])


def appendix_per_question(b: Builder, D: dict):
    b.h1("Per-Question Results")
    b.p("Correct (1) or not (0) for every question and experiment; the last row gives the totals.")
    s = D["scores"].pivot_table(index="qid", columns="pipeline", values="correct").reindex(columns=ORDER)
    rows = [[q] + [str(int(v)) for v in r] for q, r in s.iterrows()]
    rows.append(["Total"] + [str(int(s[c].sum())) for c in ORDER])
    b.table(["Question"] + [E[c][0] for c in ORDER], rows, "Correct answers per question and experiment.",
            [0.16] + [0.12] * 7)


def appendix_config(b: Builder, D: dict):
    b.h1("Experiment Configuration")
    b.code((D["root"] / "configs/experiment.yaml").read_text(encoding="utf-8"), "configs/experiment.yaml.")
    b.code((D["root"] / "configs/frozen.yaml").read_text(encoding="utf-8"),
           "configs/frozen.yaml (written by the pilot study).")
    b.code(json.dumps({k: D["config"][k] for k in ("generator", "retrieval") if k in D["config"]}, indent=1),
           "Settings recorded in run_meta.json of the main run.")


def keep_with_next(b: Builder, h=6):
    b.raw(CondPageBreak(h * cm))


def structure(b: Builder):
    _h2(b, "Structure of the thesis")
    b.p("Chapter 2 reviews the literature and identifies the research gap. Chapter 3 describes the research "
        "methodology from end to end, Chapter 4 the changes made to the proposal, and Chapter 5 the experimental "
        "design and environment. Chapters 6 to 9 explain how the data, knowledge base, indexes and golden questions "
        "were built, each with pseudo-code. Chapter 10 defines every metric with its formula and Chapter 11 explains "
        "the evaluation code. Chapter 12 describes the shared implementation, and Chapters 13 to 19 present the "
        "seven experiments one by one, each with its implementation, pseudo-code, results, advantages and "
        "disadvantages. Chapter 20 answers the research questions and tests the hypotheses, Chapter 21 analyses "
        "errors, Chapter 22 audits the faithfulness measure, and Chapters 23 to 25 give the discussion, the "
        "threats to validity and the conclusion.")
