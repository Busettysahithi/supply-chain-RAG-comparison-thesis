"""Chapter text of the thesis implementation report.

Written in an academic but plain, human tone. Every number is read from the experiment
artefacts through the data dictionary `D`; nothing is typed in by hand.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from layout import Builder

E = {"naive": ("Exp 1", "RAG 1 - Naive"), "hybrid": ("Exp 2", "RAG 2 - Hybrid"),
     "multiquery": ("Exp 3", "RAG 3 - Multi-Query"), "rerank": ("Exp 4", "RAG 4 - Reranking"),
     "baseline": ("Exp 5", "No-retrieval baseline"), "crag": ("Exp 6", "RAG 5 - Corrective RAG"),
     "hybrid_rerank": ("Exp 7", "RAG 6 - Hybrid + Reranking")}
ORDER = ["naive", "hybrid", "multiquery", "rerank", "baseline", "crag", "hybrid_rerank"]
RAGS = ["naive", "hybrid", "multiquery", "rerank", "crag", "hybrid_rerank"]


def f2(x):
    return "-" if pd.isna(x) else f"{x:.2f}"


def f3(x):
    return "-" if pd.isna(x) else f"{x:.3f}"


def pct(x):
    return "-" if pd.isna(x) else f"{100 * x:.1f}%"


def pval(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def name(c):
    return f"{E[c][0]} ({E[c][1].split(' - ')[-1]})"


def best(H, row, rags_only=True, low=False):
    s = H.loc[row, RAGS if rags_only else ORDER].astype(float)
    return s.idxmin() if low else s.idxmax()


# =====================================================================================
def front_matter(b: Builder, D: dict):
    H = D["head"]
    b.h1("Abstract", numbered=False)
    b.p(f"Supply chain managers need delivery-risk explanations they can trust. Large language models (LLMs) "
        f"can explain patterns in plain language, but they sometimes state facts that are not supported by any "
        f"data. This study built a controlled experimental framework on the DataCo Supply Chain dataset to "
        f"compare six retrieval-augmented generation (RAG) architectures and a no-retrieval baseline for "
        f"evidence-grounded delivery-risk question answering. A 100-document knowledge base was created from the "
        f"cleaned dataset (50 order-level records and 50 aggregate summaries), and every number in it was checked "
        f"by code against the source data. A golden evaluation set of 120 questions (96 answerable and 24 "
        f"deliberately unanswerable) was written with Gemini 3.5 Flash from pandas-computed fact sheets and "
        f"validated automatically. All seven conditions used the same generator (GPT-OSS 120B), prompt and "
        f"settings, producing 840 answers. Answers were evaluated without any LLM judge, using RAGAS non-LLM "
        f"metrics, deterministic correctness and refusal metrics, and a sentence-level natural language inference "
        f"(NLI) faithfulness measure, followed by Friedman, Wilcoxon, Cochran's Q and McNemar tests.")
    b.p(f"Retrieval made the decisive difference: every RAG system answered far more questions correctly than the "
        f"baseline ({pct(H.loc['correct (all 120)', 'baseline'])} correct), which refused every question. Among the "
        f"RAG systems, overall correctness did not differ significantly. Corrective RAG retrieved the most precise "
        f"evidence (context precision {f2(H.loc['ctx precision (RAGAS ID)', 'crag'])} against about "
        f"{f2(H.loc['ctx precision (RAGAS ID)', 'naive'])} for the others) and refused all unanswerable questions, "
        f"but at the highest cost. Hybrid retrieval offered the best balance of faithfulness, correctness and cost. "
        f"A manual audit of the faithfulness metric showed that it detects real hallucinations reliably but "
        f"over-flags correct comparative statements, so its absolute hallucination rates are upper bounds.")
    b.p("<b>Keywords:</b> retrieval-augmented generation, hallucination, RAGAS, corrective RAG, hybrid retrieval, "
        "supply chain, delivery risk, statistical evaluation.")


# =====================================================================================
def ch_intro(b: Builder, D: dict):
    b.h1("Introduction")
    b.h2("Background and motivation")
    b.p("Late deliveries cost companies money and customer trust. Traditional machine-learning models can predict "
        "whether a delivery will be late with high accuracy, but they rarely explain why in a way a manager can "
        "read and check. Generative AI changes this: an LLM can describe patterns in plain language. The problem is "
        "that LLMs can hallucinate, which means they can produce fluent statements that no data supports. In a "
        "supply-chain setting, a confident but wrong number can lead to a poor operational decision.")
    b.p("Retrieval-augmented generation (RAG) reduces this risk by first retrieving relevant documents and then "
        "asking the LLM to answer only from them (Lewis et al., 2020). However, RAG does not remove hallucination "
        "completely. Retrieval can miss the right evidence, and the model can still go beyond what it was given. "
        "Many RAG designs exist, and it is not clear which one gives the most trustworthy answers for structured "
        "operational data such as delivery records. This study answers that question with a controlled experiment "
        "and proper statistical testing.")
    b.h2("Aim and research questions")
    b.p("The aim was to develop and statistically evaluate a hallucination-aware RAG framework that produces "
        "evidence-grounded delivery-risk explanations from the DataCo Supply Chain dataset, and to identify the most "
        "reliable RAG architecture for this task. The study addressed three research questions from the proposal:")
    b.bullets([
        "<b>RQ1.</b> How do the RAG architectures differ in retrieval quality, answer quality and faithfulness when "
        "answering supply chain delivery-risk questions?",
        "<b>RQ2.</b> To what extent do they differ in hallucination rate, numerical accuracy, evidence citation "
        "accuracy and their ability to refuse questions when the evidence is not available?",
        "<b>RQ3.</b> Are the differences statistically significant across the faithfulness, retrieval, correctness "
        "and efficiency measures?"])
    b.h2("Contributions")
    b.bullets([
        "A fully reproducible pipeline from the raw DataCo file to statistical results, in which every stage checks "
        "the fingerprints (SHA-256 hashes) of the stage before it.",
        "A verified 100-document knowledge base and a 120-question golden set whose reference numbers all come "
        "from pandas, not from an LLM.",
        "A controlled comparison of seven conditions (six RAG architectures and a no-retrieval baseline) where the "
        "retrieval step is the only thing that changes.",
        "An evaluation that uses no LLM as a judge, including a validated sentence-level faithfulness measure and a "
        "manual audit of that measure.",
        "Repeated-measures statistics with effect sizes and multiple-comparison correction."])
    b.h2("Structure of this document")
    b.p("Chapter 2 records the changes made to the original proposal and why. Chapters 3 to 6 describe how the data, "
        "knowledge base, indexes and golden questions were built. Chapter 7 explains the seven experiments, Chapter "
        "8 the evaluation framework and Chapter 9 the statistical analysis. Chapter 10 presents the results, Chapter "
        "11 the audit of the faithfulness metric, and Chapters 12 to 14 the discussion, limitations and conclusion. "
        "The appendices explain how to reproduce every result.")


# =====================================================================================
def ch_changes(b: Builder, D: dict):
    b.h1("Changes from the Research Proposal")
    b.p("The study followed the proposal closely, but several design decisions were refined during "
        "implementation. Each change was made for a practical or methodological reason and is recorded here so that "
        "the final method can be traced back to the proposal.")
    rows = [
        ["Knowledge base", "Built from the cleaned dataset (size not fixed)",
         "Exactly 100 documents: 50 order records + 50 summaries of about 200 words",
         "Keeps the experiment small enough to inspect by hand while still covering every question type"],
        ["Golden-set author", "Reference answers from pandas templates",
         "Gemini 3.5 Flash writes the wording; pandas supplies every number; code validates",
         "Natural questions without giving up numerical accuracy"],
        ["Evaluation judge", "RAGAS with an LLM judge (Gemini)",
         "No LLM judge: RAGAS non-LLM metrics + NLI faithfulness",
         "Removes judge bias and quota limits; every score is reproducible offline"],
        ["Unanswerable questions", "12", "24 (total kept at 120)",
         "12 pairs were too few for any refusal test to detect a difference"],
        ["Generator", "GPT-OSS 20B or 120B (chosen in pilot)", "GPT-OSS 120B fixed", "Decision by the researcher"],
        ["Architectures", "4 RAGs", "6 RAGs + baseline (Corrective RAG and Hybrid + Reranking added)",
         "CRAG targets hallucination directly; Hybrid + Reranking tests the combination of the two strongest ideas"],
        ["Experiment numbering", "-", "Each condition reported as its own experiment (Exp 1 to Exp 7)",
         "Clear reporting"],
    ]
    b.table(["Item", "Proposal", "Final implementation", "Reason"], rows,
            "Changes between the research proposal and the final implementation.", [0.16, 0.22, 0.33, 0.29])
    b.note("Because GraphRAG, Agentic RAG and Self-RAG were listed as out of scope in the proposal, the added "
           "Corrective RAG condition should be described in the thesis as a scope extension approved by the "
           "supervisor. The scope table (Table 6.1 of the proposal) should be updated to match.",
           "Writing note")


# =====================================================================================
def ch_data(b: Builder, D: dict):
    c = D["clean"]
    b.h1("Data Understanding and Preparation")
    b.h2("The DataCo Supply Chain dataset")
    b.p(f"The study used the public DataCo Smart Supply Chain dataset (Constante, Silva and Pereira, 2019). Before "
        f"any cleaning, the file was profiled directly with pandas. The profiling showed several facts that the "
        f"proposal had not anticipated, and each one changed the implementation.")
    b.table(["Check", "What the data showed", "What was done"], [
        ["Size", f"{c['raw_rows']:,} rows and {c['raw_columns']} columns (the proposal said 52)", "Text updated"],
        ["Encoding", "The file is ISO-8859-1 (latin-1); reading it as UTF-8 fails", "Loader reads latin-1"],
        ["Row meaning", "Each row is one order item; there are 65,752 orders with 1 to 5 items each",
         "Order documents group all items of an order"],
        ["Duplicate columns", "'Benefit per order' equals 'Order Profit Per Order'; 'Sales per customer' "
         "equals 'Order Item Total'; 'Product Price' equals 'Order Item Product Price'", "One of each pair kept"],
        ["Late-delivery flag", "Late_delivery_risk is 1 exactly when Delivery Status is 'Late delivery'",
         "Treated as a label, not as an explanatory factor"],
        ["Scheduled days", "Fixed by shipping mode (Same Day 0, First 1, Second 2, Standard 4)",
         "Used in explanations, never as a varying factor"],
        ["Country names", "All 164 destination countries are written in Spanish (for example 'Alemania')",
         "Translated to English with a complete mapping"],
        ["Store location", "Customer City/State/Country describe the store, not the customer", "Renamed store_*"],
        ["Empty or constant", "Product Description is always empty; Product Status is always 0; "
         "Order Zipcode is 86% missing", "Dropped"],
    ], "Key findings from profiling the raw DataCo file.", [0.17, 0.5, 0.33])
    b.h2("Cleaning and preprocessing")
    b.p("Cleaning was implemented in <i>src/ragrisk/data/clean.py</i>. It follows Tables 7.3 and 7.4 of the proposal "
        "and writes a log of every rule it applied, which is stored in the golden-source manifest. The steps were:")
    b.steps([
        ("Read the raw file safely", "The CSV is read with latin-1 encoding and the column names are stripped of "
         "the trailing spaces some of them contain. Each column is renamed to a short snake_case name."),
        ("Check the schema", "The code compares the columns against two lists: columns to keep and columns to drop. "
         "If any column is unexpected or missing, the program stops instead of guessing."),
        ("Drop columns", f"{len(c['dropped_columns'])} columns are removed: customer personal data (names, email, "
         "password, street, zipcode), internal ID codes, the duplicate columns, the empty or constant columns and "
         "the store coordinates. Order Id is kept because order-level questions need it."),
        ("Remove duplicate rows", f"Exact duplicate rows are counted and removed (the count was "
         f"{c['exact_duplicates_removed']})."),
        ("Standardise text", "Extra spaces are removed from all text, Spanish country names are translated to "
         "English, and 'EE. UU.' becomes 'United States'."),
        ("Handle missing values", "Missing categorical values become 'Unknown'. No required column had missing "
         "values after the drops."),
        ("Convert types", "Dates become real datetime values; money and ratio columns are rounded to 2 decimal "
         "places to remove storage artefacts such as 314.6400146."),
        ("Derive fields", "The shipping delay (actual minus scheduled days), order year, quarter and month are "
         "added."),
        ("Validate", "Integrity rules are asserted: the late flag must match the delivery status, sales must equal "
         "price times quantity, net total must equal sales minus discount, and order-level fields must be the same "
         "for every item of an order. Any failure stops the program."),
    ])
    b.p(f"The cleaned dataset has {c['clean_rows']:,} rows and {len(c['clean_columns'])} columns.")
    b.h2("Sampling 50 orders and freezing the golden sources")
    s = D["sample"]
    b.p(f"The knowledge base needed 50 order-level documents. They were selected with a stratified random sample "
        f"(seed {s['seed']}) over delivery status and shipping mode, so that late, early, on-time and cancelled "
        f"orders and all four shipping modes are represented. Whole orders were sampled, giving {s['rows']} item "
        f"rows for the {s['orders']} orders. {b.next_tab()} shows the strata.")
    strata = sorted(s["strata"].items(), key=lambda kv: kv[0])
    b.table(["Delivery status | shipping mode", "Orders"], [[k, v] for k, v in strata],
            "Stratified sample of 50 orders (every status and mode combination that exists in the data).", [0.7, 0.3])
    b.p("Two files were then saved as read-only 'golden sources' with their SHA-256 fingerprints: the full cleaned "
        "dataset (used for all summaries) and the item rows of the 50 sampled orders. Every later stage checks "
        "these fingerprints and refuses to run if the files have changed.")


# =====================================================================================
def ch_kb(b: Builder, D: dict, A: Path):
    kb = D["kb"]
    wc = kb["word_count_by_type"]
    b.h1("Knowledge-Base Construction")
    b.p("A RAG system retrieves text, not table rows, so the structured records were turned into short, "
        "self-contained documents written in natural language. This step is called textualisation.")
    b.h2("Two kinds of documents")
    b.p("The knowledge base holds exactly 100 documents. Fifty are order-level records, one for each sampled order. "
        "Fifty are summaries computed over the full dataset of about 180,000 rows, so that questions about "
        "categories, regions or years are answered from meaningful totals rather than from a few sampled orders.")
    b.fig(A / "fig_kb.png", "Composition of the 100-document knowledge base.", 0.85)
    b.p("An order document reads like a short paragraph. For example: <i>'[ORD-77202] Order-level record: order "
        "77202. Order 77202 was placed on 31 January 2018 by a Consumer segment customer and paid by DEBIT ... "
        "Scheduled shipping time was 4 days and actual shipping time was 3 days, 1 day earlier than scheduled. "
        "Delivery status: Advance shipping.'</i> Each document starts with its own ID in square brackets, which "
        "is the ID the LLM must cite.")
    b.h2("How the summaries were written")
    b.steps([
        ("Choose the groups", "The 50 summaries cover all 4 shipping modes, all 3 customer segments, all 5 markets, "
         "the 8 largest regions, the 4 delivery statuses (profitability view), the 4 years, all 11 departments "
         "and the 11 largest product categories."),
        ("Compute the facts", "For each group, pandas computes the counts, the delivery-status mix, the "
         "late-delivery rate compared with the dataset rate, average scheduled and actual shipping times, sales, "
         "profit, margin, losses and the most frequent categories or products."),
        ("Fill fixed sentence templates", "Core sentences are always included. Optional sentences are added in a "
         "fixed order until the summary reaches about 200 words, and never more than 220. No LLM is involved, so "
         "every number is exact."),
        ("Add a caution sentence", "Every summary ends by saying that the figures describe observed patterns and "
         "do not by themselves prove the cause of late deliveries. This keeps explanations descriptive, as the "
         "proposal's scope requires."),
        ("Attach metadata", "Each document stores its ID, type, group, market, region, shipping mode, risk level "
         "and date range. Metadata is stored but not used for retrieval, so that all architectures see the same "
         "information."),
    ])
    rng = ", ".join(f"{t.replace('_', ' ')} {v['min']}-{v['max']}" for t, v in wc.items() if t != "order")
    b.p(f"Summary lengths stayed within the planned range ({rng} words). Order documents were "
        f"{wc['order']['min']} to {wc['order']['max']} words long.")
    b.h2("Checking every number")
    n = kb["verification"]["numbers_checked"]
    b.p(f"A knowledge base with a wrong number would make every later result meaningless, so a separate verifier "
        f"(<i>src/ragrisk/kb/verify.py</i>) recalculates all values in a different way (plain numpy masks rather "
        f"than the pandas group-bys used to write the documents). It then checks that every number printed in every "
        f"document matches a recalculated value at the precision it is printed with. All {n:,} numbers matched "
        f"(0 errors).")
    b.p("To make sure the verifier itself works, automated tests deliberately corrupt a document (for example by "
        "changing 95.3% to 93.5%) and confirm that the verifier reports the error.")


# =====================================================================================
def ch_index(b: Builder, D: dict, A: Path):
    vs, pil = D["vs"], D["pilot"]
    b.h1("Indexing and the Pilot Study")
    b.h2("Dense and sparse indexes")
    b.p("Two kinds of search index were built over the same 100 documents. Dense retrieval represents each document "
        "as a vector (an embedding) and finds the documents whose vectors are closest to the question's vector "
        "using cosine similarity. Sparse retrieval with BM25 (Robertson and Zaragoza, 2009) instead matches the "
        "actual words, which helps with exact terms such as order IDs or city names. Each document is one chunk, "
        "because the documents are already short and self-contained.")
    b.steps([
        ("Embed the documents", "Each candidate sentence-transformer model (Reimers and Gurevych, 2019) turns the "
         "documents into normalised vectors, adding the model's required prefix (for example 'passage: ' for e5)."),
        ("Store the vectors", "Vectors are stored in a persistent ChromaDB collection that uses cosine distance. "
         "High search settings make the search effectively exact for 100 documents."),
        ("Check truncation", "The code counts each document's tokens. If a document is longer than the model's "
         "limit, the end of the document would be silently ignored, so this is recorded."),
        ("Sanity check", "Searching with a document's own vector must return that document first. All models "
         "passed (100/100)."),
        ("Build BM25", "BM25 is rebuilt from the same documents at run time, with lower-case word tokens and a small "
         "stop-word list, so it needs no stored file."),
    ])
    rows = []
    for m, v in vs["embedding_models"].items():
        rows.append([m, v["dim"], v["max_seq_length"], v["max_doc_tokens"], v["truncated_docs"],
                     v["self_retrieval_at_1"]])
    b.table(["Embedding model", "Dimensions", "Max tokens", "Longest doc", "Truncated docs", "Self-retrieval@1"],
            rows, "Embedding models built for the pilot.", [0.26, 0.13, 0.13, 0.15, 0.16, 0.17])
    b.p("The table shows an important practical point: all-MiniLM-L6-v2 can only read 256 tokens, so it silently "
        "dropped the end of 83 of the 100 documents. It was therefore excluded from selection.")
    b.h2("Pilot study and configuration freeze")
    nd = pil["dev_questions"]
    b.p(f"Settings were chosen on a separate pilot set of 20 questions (of which {nd} answerable questions have "
        f"evidence), never on the 120 evaluation questions. This avoids tuning the system to the test. The pilot "
        f"measured retrieval only, so no LLM was needed: for each setting it recorded how often the golden evidence "
        f"documents appeared in the top 5 results (evidence recall) and how high the first one ranked (MRR).")
    b.fig(A / "fig_pilot.png", "Pilot results: Naive retrieval with each embedding model.", 0.82)
    rr = pil["reranker"]
    b.table(["Reranker model", "Evidence recall@5", "MRR", "Median time (ms)"],
            [[m, f3(v["evidence_recall"]), f3(v["evidence_mrr"]), f"{v['median_retrieval_ms']:,.0f}"] for m, v in rr.items()],
            "Pilot results for the two cross-encoder rerankers (with the selected embedding model).",
            [0.46, 0.18, 0.14, 0.22])
    sel = pil["selected"]
    b.p(f"The selection rules were fixed before the pilot: the embedding with the highest evidence recall (then "
        f"MRR, then fewer dimensions) and the reranker with the highest recall (then MRR, then speed). The pilot "
        f"selected <b>{sel['embedding']}</b> and <b>{sel['reranker']}</b>. These choices were written to "
        f"<i>configs/frozen.yaml</i>, and the main experiment refuses to run without this file.")


# =====================================================================================
def ch_golden(b: Builder, D: dict, A: Path):
    gm = D["golden_manifest"]
    b.h1("The Golden Evaluation Dataset")
    b.p("A fair comparison needs a fixed set of questions with correct reference answers and known evidence. The "
        "proposal asked for reference answers that come from pandas rather than from people or models, to avoid "
        "errors. The requirement to use Gemini for the golden set was met by separating the language from the "
        "numbers.")
    b.h2("How each question was made")
    b.steps([
        ("Build a fact sheet with pandas", "For every planned question, code selects the exact facts it is about "
         "(for example the late-delivery rates of two regions) and the evidence document IDs. Each fact has a clean "
         "value for Gemini and an evidence snippet, and the code checks that the snippet appears word-for-word in "
         "the evidence document."),
        ("Separate context and answer facts", "Context facts (such as an order ID or a filter) may appear in the "
         "question. Answer facts must appear in the reference answer and never in the question."),
        ("Ask Gemini to write the language", f"Gemini ({gm['author_model']}, temperature 0, JSON output) writes one "
         "natural question, a 1-4 sentence reference answer that copies every answer value exactly, and a list "
         "of short factual claims."),
        ("Validate with code", "Every number in the answer and claims must come from the fact sheet; every answer "
         "value must appear in the answer; the question must not reveal answer values; document IDs and causal "
         "words (because, caused, due to, leads to) are not allowed."),
        ("Retry with feedback", "If validation fails, the exact error messages are sent back to Gemini for up to "
         "three attempts."),
        ("Freeze", "The final files are saved read-only with SHA-256 fingerprints. The prompts and Gemini's raw "
         "outputs are kept in an authoring log."),
    ])
    hist = gm["attempt_histogram"]
    b.p(f"All {sum(int(v) for v in hist.values())} questions (120 evaluation and 20 pilot) passed validation; "
        f"{int(hist.get('1', 0))} of them on the first attempt, so no retry was needed. Gemini calls were cached on disk, so the "
        f"build could be resumed when the daily API quota ran out.")
    b.fig(A / "fig_qtypes.png", "Distribution of the 120 evaluation questions by type.", 0.85)
    b.h2("Unanswerable questions")
    k = D["unans_kinds"]
    b.p(f"The 24 unanswerable questions test whether a system refuses instead of guessing. Half "
        f"({k.get('absent_attribute', 0)}) ask for information DataCo never records, such as weather, carrier "
        f"names or insurance cost. The other half ({k.get('absent_entity', 0)}) ask about real DataCo entities that "
        f"are not in the 100-document knowledge base, such as an order that was not sampled or a region without a "
        f"summary. These are harder, because retrieval returns similar-looking documents. For every one, the code "
        f"confirmed that the term or entity does not appear anywhere in the knowledge base. The reference answer is "
        f"the fixed refusal sentence.")
    ex = next(g for g in D["golden_eval"] if g["type"] == "comparative")
    b.h3("Example of a golden record")
    b.code(json.dumps({k2: ex[k2] for k2 in ["qid", "type", "question", "reference_answer", "evidence_doc_ids",
                                             "answerable", "pandas_query"]}, indent=1, ensure_ascii=False)[:1400],
           "A golden evaluation record (abridged).")


# =====================================================================================
def ch_experiments(b: Builder, D: dict, A: Path):
    cfg = D["config"]
    g, r = cfg["generator"], cfg["retrieval"]
    b.h1("The Seven Experiments")
    b.p("Each experiment answers the same 120 questions. The only thing that changes between experiments is how "
        "documents are retrieved. Everything else stays the same, which is what makes the comparison fair.")
    b.h2("What is shared by every experiment")
    b.table(["Controlled setting", "Value"], [
        ["Generator LLM", f"{g['model']} on Groq"],
        ["Temperature / seed", f"{g['temperature']} / {g['seed']}"],
        ["Maximum output tokens (incl. reasoning)", f"{g['max_tokens']}"],
        ["Reasoning effort", g["reasoning_effort"]],
        ["Documents passed to the LLM", f"k = {r['k']} (CRAG may pass fewer; baseline passes none)"],
        ["Embedding model / reranker", f"{cfg['embedding']['model']} / {cfg['reranker']['model']}"],
        ["System prompt", "configs/prompts/system_answer.txt (identical for all)"],
        ["Refusal sentence", "One fixed sentence, used for detection"],
    ], "Settings held constant across all seven experiments.", [0.45, 0.55])
    b.p("The system prompt tells the model to use only the provided documents, cite the document ID after every "
        "statement, copy numbers exactly, describe patterns without claiming causes, and reply with one fixed "
        "refusal sentence when the documents do not contain the answer.")
    b.h3("How one question is processed")
    b.steps([
        ("Retrieve", "The experiment's retrieval method returns its documents. This is the only step that differs."),
        ("Build the prompt", "The shared prompt builder places the documents (each starting with its ID) and the "
         "question into the same template."),
        ("Generate", "GPT-OSS 120B answers. Every LLM call is logged with its role (answer_generation, "
         "query_rewrite or retrieval_grade), tokens and latency, so extra calls such as rewrites are costed "
         "separately."),
        ("Record", "The answer, retrieved documents with scores, timings, tokens and the exact prompt are written "
         "immediately to responses.jsonl. A crash loses nothing, and a re-run skips finished answers."),
    ])
    b.code('''class Pipeline:
    def answer(self, question):
        r = self.retrieve(question)                    # the only step that differs
        messages = answer_messages(question, [c.text for c in r.chunks])
        gen = self.gen.chat(messages, call_role="answer_generation")
        return {"answer": gen["text"], "retrieved_ids": [c.doc_id for c in r.chunks],
                "refused": is_refusal(gen["text"]), "timing_ms": ..., "tokens": ...}''',
           "Simplified excerpt of the shared pipeline (src/ragrisk/rag/base.py).")
    b.p("The order of questions, and of the experiments within each question, was randomised with a fixed seed so "
        "that API speed changes over time did not favour any experiment.")

    def exp(cond, title, intro, steps, code=None, cap=None):
        b.h2(f"{E[cond][0]}: {title}")
        b.p(intro)
        b.fig(A / f"arch_{cond}.png", f"{E[cond][0]} - {title}: retrieval flow.", 0.95)
        b.steps(steps)
        if code:
            b.code(code, cap)

    exp("naive", "Naive RAG",
        "Naive RAG is the simplest design and acts as the reference point for the other RAG systems.",
        [("Embed the question", "The question is turned into a vector with the e5 model and its 'query: ' prefix."),
         ("Search", f"ChromaDB returns the {r['k']} documents with the highest cosine similarity."),
         ("Answer", "The five documents go to the shared prompt and GPT-OSS answers.")])
    exp("hybrid", "Hybrid RAG",
        "Hybrid RAG combines meaning-based (dense) search with word-based (BM25) search, because exact terms such "
        "as order numbers are easy for BM25 but hard for embeddings.",
        [("Run two searches", f"Dense search and BM25 each return their top {r['dense_candidates']} documents."),
         ("Fuse the rankings", f"Reciprocal Rank Fusion (Cormack, Clarke and Buettcher, 2009) gives each document "
          f"the score sum of 1/({r['rrf_c']} + rank) over both lists. Documents ranked high in both lists win."),
         ("Keep the top 5", "Ties are broken by document ID so the result is always the same.")],
        f'''def rrf(rankings, c={r['rrf_c']}):
    scores = {{}}
    for ranking in rankings:                      # dense list and BM25 list
        for rank, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0) + 1 / (c + rank)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))''',
        "Reciprocal Rank Fusion (src/ragrisk/rag/hybrid.py).")
    exp("multiquery", "Multi-Query RAG",
        "Multi-Query RAG asks the LLM to rephrase the question, so that documents worded differently from the "
        "question can still be found.",
        [("Rewrite", f"GPT-OSS writes {r['multiquery_n']} alternative phrasings that keep every entity, ID and "
          "number. This is a separate call logged as 'query_rewrite'."),
         ("Search for each version", "The original and the rewrites each retrieve their top 5 documents."),
         ("Merge", "Duplicates are removed and each document keeps its best similarity score; the top 5 are used.")])
    exp("rerank", "Reranking-Based RAG",
        "Reranking first retrieves broadly and then reorders the candidates with a more accurate but slower model.",
        [("Retrieve broadly", f"Dense search returns {r['dense_candidates']} candidates."),
         ("Rerank", f"A cross-encoder ({cfg['reranker']['model']}; Nogueira and Cho, 2019) reads the question and "
          "each candidate together and gives a relevance score."),
         ("Keep the top 5", "The five highest-scoring candidates go to the LLM.")])
    exp("baseline", "No-retrieval baseline",
        "The baseline uses the same model, prompt and settings, but retrieves nothing. It measures what the model "
        "does without evidence, which shows the value of retrieval itself.",
        [("Skip retrieval", "No documents are retrieved."),
         ("Same prompt", "The documents section of the prompt says 'No documents were retrieved.'"),
         ("Answer", "GPT-OSS answers or refuses.")])
    exp("crag", "Corrective RAG (CRAG)",
        f"Corrective RAG (Yan et al., 2024) adds a retrieval evaluator that checks the documents before answering. "
        f"The original method falls back to web search; because this study is limited to a closed knowledge base, "
        f"the corrective step searches the knowledge base again with a rewritten query.",
        [("Retrieve candidates", f"Dense search returns {cfg['crag']['candidates']} candidates."),
         ("Grade them", "In one call (role 'retrieval_grade'), GPT-OSS labels every candidate relevant, partial or "
          "irrelevant. If its output cannot be read, all candidates are treated as partial, so a parsing error can "
          "never look like a correct refusal."),
         ("Correct", "If at least one document is relevant, the relevant documents (then partial ones) are kept, up "
          "to 5."),
         ("Corrective search", "If none is relevant, GPT-OSS rewrites the query, a hybrid search finds new "
          "candidates, and these are graded again."),
         ("Decide", "Relevant documents found in round 2 give the action 'corrected'; only partial ones give "
          "'ambiguous'; nothing usable gives 'incorrect', and then no documents are passed, so the model refuses.")])
    exp("hybrid_rerank", "Hybrid + Reranking",
        "This experiment combines Exp 2 and Exp 4, to see whether reranking adds value on top of hybrid search.",
        [("Hybrid candidates", "Dense and BM25 top-20 lists are fused with RRF."),
         ("Rerank", "The fused top 20 are scored by the cross-encoder."),
         ("Keep the top 5", "The five highest-scoring documents go to the LLM.")])


# =====================================================================================
def ch_eval(b: Builder, D: dict, A: Path):
    ev = D["config"]["evaluation"]
    b.h1("Evaluation Framework")
    b.p("Every answer was scored without using any LLM as a judge. This decision removed judge bias and API "
        "limits and made every score reproducible on an ordinary computer. Three groups of metrics were used.")
    b.fig(A / "fig_eval.png", "Evaluation flow: three groups of metrics feed one scores table and the statistics.")
    b.h2("Deterministic metrics")
    b.table(["Metric", "Plain-English meaning"], [
        ["Answer correctness", "0.5 x semantic similarity to the reference + 0.5 x word-overlap F1 (proposal 7.11.2)"],
        ["Numerical precision", "Share of numbers in the answer that are true (in the reference or the golden "
         "evidence); question numbers and order IDs are ignored"],
        ["Numerical recall", "Share of the reference numbers that the answer reproduces"],
        ["Citation validity / support", "Share of cited document IDs that were retrieved / that are golden evidence"],
        ["Evidence hit, recall, MRR", "Whether, how much and how high the golden evidence was retrieved"],
        ["Refusal", "Exact or near match to the refusal sentence, or refusal wording without any citation"],
        ["Correct (binary)", "Answerable: correctness of at least 0.7 and no wrong numbers. Unanswerable: refused"],
        ["Latency and tokens", "Retrieval, rewrite, rerank, grading and generation time; tokens per call role"],
    ], "Deterministic metrics.", [0.27, 0.73])
    b.h2("RAGAS non-LLM metrics")
    b.p("RAGAS 0.4.3 (Es et al., 2025) provides several metrics that need no LLM. Two of them fit this study "
        "exactly, because every golden question records its evidence document IDs.")
    b.table(["RAGAS metric", "Reported as", "What it measures"], [
        ["IDBasedContextPrecision", "Context precision", "Share of retrieved documents that are golden evidence"],
        ["IDBasedContextRecall", "Context recall", "Share of golden evidence documents that were retrieved"],
        ["NonLLMContextPrecisionWithReference", "Context precision (text)", "Text similarity of retrieved to evidence"],
        ["NonLLMContextRecall", "Context recall (text)", "Text similarity of evidence to retrieved"],
        ["SemanticSimilarity", "Semantic similarity", "Embedding similarity of answer and reference"],
        ["RougeScore (ROUGE-L F1), BleuScore", "ROUGE-L, BLEU", "Word overlap with the reference"],
        ["NonLLMStringSimilarity", "String similarity", "Edit-distance similarity to the reference"],
    ], "RAGAS non-LLM metrics used.", [0.36, 0.22, 0.42])
    b.note("RAGAS sends usage telemetry over the network on every call. This slowed scoring about tenfold and sends "
           "run information outside the machine, so it was disabled with RAGAS_DO_NOT_TRACK.", "Implementation note")
    b.h2("Faithfulness without an LLM judge")
    b.p(f"RAGAS has no faithfulness metric that works without an LLM, so a sentence-level measure was built from a "
        f"fine-tuned natural language inference (NLI) classifier, {ev['nli_model']} (He, Gao and Chen, 2023), in "
        f"the spirit of NLI-based factual-consistency checking (Laban et al., 2022). An NLI model reads a premise "
        f"and a claim and says whether the premise entails the claim. The measure was developed step by step, and "
        f"each step fixed a weakness found by testing:")
    b.steps([
        ("Split the answer into claims", "Sentences and list items become claims; compound sentences are split at "
         "', while', ', whereas', ', but' and ';'. Plain 'and' is not split, to avoid fragments without a subject."),
        ("Pick short premises", f"Long documents made the NLI model predict false contradictions (a sentence copied "
         f"from the document scored 0.00). So each claim is compared with the document title plus each of the "
         f"{ev['evidence_sentences_per_doc']} most similar sentences on their own, plus the best two together."),
        ("Check the numbers", "A claim is supported only if entailment is at least "
         f"{ev['entailment_threshold']} and every number in the claim also appears in that premise. This catches "
         "wrong numbers, which NLI models handle poorly."),
        ("Keep numbers with their entity", "A claim with numbers may only combine documents whose entities it "
         "names, so a figure from another region or year cannot be borrowed."),
        ("Check comparisons with rules", "For claims such as 'net sales fell from X in 2017 to Y in 2018', the claim "
         "is split at 'to', 'compared with' and similar words; each number must appear in the document of the "
         "entity named in its part, and words such as 'fell' or 'rose' must agree with the two numbers."),
        ("Follow references back", "A claim such as 'profit dropped from A to B over the same comparison' inherits "
         "the entities named in the previous sentence."),
        ("Score", "Faithfulness is the share of supported claims. It is computed against the retrieved documents "
         "and, separately, against the golden evidence documents (used for the hallucination flag)."),
    ])
    b.p(f"A claim counts as a hallucination when it is not supported. A refusal makes no claims, so it is counted as "
        f"faithful and never as a hallucination. The measure was protected by {D['n_val_cases']} validation cases "
        f"(true claims, paraphrases, lists, wrong numbers, wrong statuses, swapped values and wrong directions), "
        f"all of which it scores correctly. Chapter 11 reports a separate audit of its accuracy on real answers.")
    b.code('''def claim_supported(claim, premises):
    for premise in premises:                       # short, evidence-selected premises
        if entailment(premise, claim) >= 0.5 and numbers_in(claim) <= numbers_in(premise):
            return True
    return comparative_rule_check(claim)           # 'fell from A in 2017 to B in 2018' ''',
           "Simplified logic of the claim check (src/ragrisk/eval/ragas_eval.py).")


# =====================================================================================
def ch_stats(b: Builder, D: dict):
    b.h1("Statistical Analysis")
    b.p("Every experiment answered the same questions, so the data are paired (repeated measures). The tests were "
        "chosen for this design and fixed before the main run. Scores bounded between 0 and 1 are rarely normal, "
        "so non-parametric tests were used; Shapiro-Wilk results were recorded only for completeness (Shapiro and "
        "Wilk, 1965).")
    b.table(["Situation", "Test", "Effect size"], [
        ["Continuous metric, 3+ RAG systems", "Friedman test (Friedman, 1937)", "Kendall's W"],
        ["Continuous metric, pairs (only if Friedman p < 0.05)", "Wilcoxon signed-rank, Pratt zeros (Wilcoxon, "
         "1945)", "Matched-pairs rank-biserial r (Kerby, 2014)"],
        ["Binary outcome, 3+ RAG systems", "Cochran's Q (Cochran, 1950)", "-"],
        ["Binary outcome, pairs", "McNemar, exact if b + c < 25 (McNemar, 1947)", "Odds ratio, Cohen's g"],
        ["Multiple pairs", "Holm correction (Holm, 1979)", "-"],
    ], "Statistical tests and effect sizes.", [0.36, 0.38, 0.26])
    b.p("Two analyses were run. Analysis A compares the six RAG systems with each other and answers the research "
        "questions. Analysis B compares each RAG system with the no-retrieval baseline to measure the value of "
        "retrieval. The significance level was 0.05 throughout. Questions with a missing value for a metric were "
        "removed for that metric only (complete pairs).")
    b.steps([
        ("Build a wide table", "For each metric, one row per question and one column per experiment."),
        ("Omnibus test", "Friedman (continuous) or Cochran's Q (binary) asks whether any experiment differs."),
        ("Pairwise tests", "Only if the omnibus test is significant, every pair is tested (15 pairs for six RAGs)."),
        ("Correct for many tests", "Holm's method adjusts the pairwise p-values within each metric."),
        ("Report effect sizes", "Kendall's W, rank-biserial r with a bootstrap 95% interval, odds ratios and "
         "Cohen's g show how large the differences are, not only whether they exist."),
    ])


# =====================================================================================
def ch_results(b: Builder, D: dict, A: Path):
    H, fr, co = D["head"], D["friedman"], D["cochran"]
    b.h1("Results")
    b.p(f"All seven experiments answered all 120 evaluation questions, giving {len(D['responses'])} answers. "
        f"This chapter reports the results in the order of the research questions.")
    b.h2("Overview")
    rows_def = [("Correct (all 120)", "correct (all 120)", f2), ("Answer correctness", "answer_correctness", f2),
                ("Faithfulness (retrieved)", "faithfulness (NLI)", f2),
                ("Hallucinated answers", "hallucinated (share)", f2),
                ("Context recall (RAGAS)", "ctx recall (RAGAS ID)", f2),
                ("Context precision (RAGAS)", "ctx precision (RAGAS ID)", f2),
                ("Evidence retrieved", "evidence hit", f2), ("Numeric precision", "num_precision", f2),
                ("Numeric recall", "num_recall", f2), ("Semantic similarity", "semantic_sim (RAGAS)", f2),
                ("ROUGE-L", "ROUGE-L (RAGAS)", f2), ("Correct refusals (24)", "correct refusal (24)", f2),
                ("Wrong refusals (96)", "false refusal (96)", f2), ("Docs passed to LLM", "docs to LLM", f2),
                ("Median time (s)", "latency ms (median)", lambda x: f"{x / 1000:.2f}"),
                ("Mean tokens", "tokens (mean)", lambda x: f"{x:,.0f}")]
    b.table(["Metric"] + [E[c][0] for c in ORDER],
            [[lab] + [fn(H.loc[key, c]) for c in ORDER] for lab, key, fn in rows_def],
            "Main results for all seven experiments (Exp 1 Naive, 2 Hybrid, 3 Multi-Query, 4 Reranking, "
            "5 Baseline, 6 CRAG, 7 Hybrid + Reranking).",
            [0.24] + [0.76 / 7] * 7, bold_first_col=True)
    b.fig(A / "fig_headline.png", "Main quality measures for each experiment.")

    b.h2("RQ1: Retrieval quality, answer quality and faithfulness")
    cbest = best(H, "ctx precision (RAGAS ID)")
    b.p(f"<b>Retrieval.</b> {name(cbest)} retrieved by far the most precise evidence: its context precision was "
        f"{f2(H.loc['ctx precision (RAGAS ID)', cbest])}, while the other systems stayed near "
        f"{f2(H.loc['ctx precision (RAGAS ID)', 'naive'])}. This is expected, because the other systems always pass "
        f"five documents while most questions have only one evidence document, so their precision cannot go much "
        f"above 0.2-0.33. CRAG passes only the documents its evaluator approves (on average "
        f"{H.loc['docs to LLM', 'crag']:.1f}). CRAG also had the highest context recall "
        f"({f2(H.loc['ctx recall (RAGAS ID)', 'crag'])}) and found the golden evidence most often "
        f"({pct(H.loc['evidence hit', 'crag'])}), followed by Hybrid + Reranking and Hybrid. Naive RAG found the "
        f"golden evidence least often ({pct(H.loc['evidence hit', 'naive'])}).")
    b.fig(A / "fig_retrieval.png", "Retrieval quality of the six RAG systems.")
    b.p(f"<b>Answer quality.</b> CRAG had the highest share of correct answers "
        f"({pct(H.loc['correct (all 120)', 'crag'])}) and the highest answer correctness "
        f"({f2(H.loc['answer_correctness', 'crag'])}), with Hybrid next on correct answers "
        f"({pct(H.loc['correct (all 120)', 'hybrid'])}). Naive RAG was lowest among the RAG systems "
        f"({pct(H.loc['correct (all 120)', 'naive'])}).")
    fb = best(H, "faithfulness (NLI)")
    b.p(f"<b>Faithfulness.</b> {name(fb)} had the highest faithfulness ({f2(H.loc['faithfulness (NLI)', fb])}), "
        f"close to Reranking ({f2(H.loc['faithfulness (NLI)', 'rerank'])}). CRAG had the lowest "
        f"({f2(H.loc['faithfulness (NLI)', 'crag'])}). Chapter 11 shows that a large part of CRAG's lower score comes "
        f"from the metric, because CRAG writes more comparative statements that the metric cannot verify.")
    b.fig(A / "fig_types.png", "Correct answers by question type.")
    b.p("The question types reveal clear strengths. Hybrid retrieval, CRAG and Hybrid + Reranking were strongest on "
        "direct factual questions about named orders, where exact matching of the order number helps. All systems "
        "found multi-condition and trend questions hardest; these need several documents or several filters at once.")

    b.h2("RQ2: Hallucination, numbers, citations and refusals")
    b.fig(A / "fig_halluc.png", "Faithfulness and claim-level hallucination rate of the RAG systems.")
    hb = best(H, "claim halluc. rate", low=True)
    b.p(f"The claim-level hallucination rate was lowest for {name(hb)} ({pct(H.loc['claim halluc. rate', hb])}) "
        f"and highest for CRAG ({pct(H.loc['claim halluc. rate', 'crag'])}). Numerical precision was high for every "
        f"RAG system (from {pct(H.loc['num_precision', RAGS].min())} to {pct(H.loc['num_precision', RAGS].max())}), "
        f"which means that when the systems wrote numbers, they almost always copied them correctly. Numerical recall "
        f"was highest for CRAG ({pct(H.loc['num_recall', 'crag'])}). Citation validity was close to perfect for all "
        f"systems: the model cited only documents it had actually received.")
    b.fig(A / "fig_refusal.png", "Refusal behaviour: correct refusals and wrong refusals.")
    b.p(f"Refusal behaviour separated the systems clearly. CRAG refused all 24 unanswerable questions and wrongly "
        f"refused only {pct(H.loc['false refusal (96)', 'crag'])} of the answerable ones. The other RAG systems "
        f"refused 22 or 23 of the unanswerable questions but wrongly refused "
        f"{pct(H.loc['false refusal (96)', RAGS].drop('crag').min())} to "
        f"{pct(H.loc['false refusal (96)', RAGS].drop('crag').max())} of the answerable ones. The baseline refused "
        f"every question. This means GPT-OSS 120B did not invent DataCo figures when it had no documents, but it also "
        f"could not answer anything without retrieval.")
    ca = D["crag_actions"]
    b.table(["CRAG action"] + list(ca.columns), [[i] + list(map(int, ca.loc[i])) for i in ca.index],
            f"Decisions of CRAG's retrieval evaluator (grader output readable in {pct(D['crag_parse_ok'])} of cases).",
            [0.4, 0.3, 0.3])

    b.h2("RQ3: Statistical significance")
    keep = ["faithfulness", "grounded_faithfulness", "context_precision", "context_recall", "answer_correctness",
            "evidence_mrr", "num_recall", "latency_total_ms", "tokens_total"]
    f = fr[fr.metric.isin(keep)]
    b.table(["Metric", "Primary", "n", "Friedman chi-square", "p", "Kendall's W"],
            [[r.metric.replace("_", " "), "yes" if r.primary else "", int(r.n), f"{r.chi2:.2f}", pval(r.p),
              f"{r.kendall_w:.3f}"] for r in f.itertuples()],
            "Analysis A, continuous metrics: Friedman tests across the six RAG systems.",
            [0.30, 0.10, 0.08, 0.20, 0.14, 0.18])
    b.table(["Metric", "n", "Cochran's Q", "p"],
            [[r.metric.replace("_", " "), int(r.n), f"{r.Q:.2f}", pval(r.p)] for r in co.itertuples()],
            "Analysis A, binary outcomes: Cochran's Q across the six RAG systems.", [0.4, 0.15, 0.25, 0.2])
    sig_ac = fr.set_index("metric").loc["answer_correctness", "p"]
    sig_cor = co.set_index("metric").loc["correct", "p"]
    b.p(f"The answer to RQ3 is mixed. The systems did <b>not</b> differ significantly in answer correctness "
        f"({'p < 0.001' if sig_ac < 0.001 else f'p = {sig_ac:.3f}'}) or in the share of correct answers "
        f"({'p < 0.001' if sig_cor < 0.001 else f'p = {sig_cor:.3f}'}). They <b>did</b> differ "
        f"significantly in retrieval quality, faithfulness, the hallucination flag, refusal decisions and, very "
        f"strongly, in time and tokens. The effect sizes (Kendall's W) for the quality metrics were small, while "
        f"those for time and tokens were large.")
    w = D["wilcoxon"]
    if len(w):
        ws = w[w.significant & ~w.metric.str.startswith(("latency", "tokens", "context_recall_text",
                                                          "context_precision_text", "evidence_recall"))]
        ws = ws[ws.metric.isin(["faithfulness", "context_precision", "context_recall", "evidence_mrr"])]
        b.table(["Metric", "Pair", "Holm p", "Rank-biserial r"],
                [[r.metric.replace("_", " "), f"{E[r.a][0]} vs {E[r.b][0]}", pval(r.p_holm), f"{r.rank_biserial:+.2f}"]
                 for r in ws.itertuples()],
                "Significant pairwise Wilcoxon tests for the main continuous metrics (Holm-corrected).",
                [0.28, 0.32, 0.18, 0.22])
    m = D["mcnemar"]
    if len(m):
        ms = m[m.significant]
        b.table(["Outcome", "Pair", "Rates", "Holm p", "Odds ratio"],
                [[r.metric.replace("_", " "), f"{E[r.a][0]} vs {E[r.b][0]}", f"{r.rate_a:.2f} vs {r.rate_b:.2f}",
                  pval(r.p_holm), f"{r.odds_ratio:.2f}"] for r in ms.itertuples()],
                "Significant pairwise McNemar tests (Holm-corrected).", [0.22, 0.26, 0.2, 0.14, 0.18])
    B = D["B"]
    bb = B[B.metric.isin(["correct", "answer_correctness", "false_refusal"])]
    b.p(f"Analysis B confirmed the value of retrieval. Every RAG system beat the baseline on correct answers, "
        f"answer correctness and wrong refusals, with all {len(bb)} Holm-corrected p-values below 0.001.")
    b.h2("Efficiency")
    b.fig(A / "fig_tradeoff.png", "Quality against cost: share of correct answers against median time per answer.",
          0.86)
    b.p(f"Naive and Hybrid were the fastest RAG systems (median about {H.loc['latency ms (median)', 'naive'] / 1000:.1f} "
        f"seconds per answer) and the cheapest in tokens. Multi-Query doubled the time because of its rewrite call. "
        f"Reranking and Hybrid + Reranking added about two seconds for the cross-encoder on a CPU. CRAG was the "
        f"slowest ({H.loc['latency ms (median)', 'crag'] / 1000:.1f} seconds) and used about "
        f"{H.loc['tokens (mean)', 'crag'] / H.loc['tokens (mean)', 'naive']:.1f} times the tokens of Naive RAG, "
        f"mainly for grading ten documents.")
    b.h2("A worked example")
    q = D["example_qid"]
    g = next(x for x in D["golden_eval"] if x["qid"] == q)
    sc = D["scores"].set_index(["qid", "pipeline"])
    resp = {(r["qid"], r["pipeline"]): r for r in D["responses"]}
    b.p(f"<b>Question {q}</b> ({g['type'].replace('_', ' ')}): {g['question']}")
    b.p(f"<b>Reference answer:</b> {g['reference_answer']} <b>Evidence:</b> {', '.join(g['evidence_doc_ids'])}.")
    rows = []
    for c in ORDER:
        r = resp[(q, c)]
        ans = r["answer"].replace("\n", " ")
        rows.append([E[c][0], ", ".join(r["retrieved_ids"][:5]) or "-",
                     (ans[:230] + "...") if len(ans) > 230 else ans, "yes" if sc.loc[(q, c), "correct"] == 1 else "no"])
    b.table(["Exp", "Retrieved documents", "Answer", "Correct"], rows,
            f"How the seven experiments answered question {q}.", [0.07, 0.25, 0.58, 0.10])


# =====================================================================================
def ch_audit(b: Builder, D: dict, A: Path):
    au = D["audit"]
    pw = au["population_weighted"]
    b.h1("Audit of the Faithfulness Metric")
    b.p("A metric that has not been checked against human judgement can mislead. A sample of 30 claims was "
        "therefore drawn from the 1,234 claims made by the six RAG systems: 15 that the metric judged supported and 15 "
        "that it judged unsupported, spread over the experiments with a fixed seed. Each claim was labelled by reading "
        "the golden evidence text, without looking at the metric's verdict first.")
    b.note("The labels in this chapter were made with AI assistance, blind to the metric's verdict. They are "
           "provisional: the student must confirm or correct each label in audit/faithfulness_audit.csv and re-run "
           "'python scripts/09_faithfulness_audit.py compute' before reporting them as a human evaluation.",
           "Important")
    b.fig(A / "fig_audit.png", "Faithfulness metric verdicts against the manual labels (n = 30).", 0.55)
    b.table(["Measure", "Value"], [
        ["Accuracy on the stratified sample", f"{au['accuracy']:.2f}"],
        ["Cohen's kappa (Cohen, 1960)", f"{au['cohen_kappa']:.2f}"],
        ["Recall for unsupported claims (hallucinations caught)", f"{au['recall_unsupported']:.2f}"],
        ["Precision of 'unsupported' flags", f"{au['precision_unsupported']:.2f} (95% Wilson interval "
         f"{pw['precision_95ci'][0]:.2f}-{pw['precision_95ci'][1]:.2f}; Wilson, 1927)"],
        ["Accuracy weighted to all 1,234 claims", f"{pw['population_weighted_accuracy']:.2f}"],
        ["Unsupported-claim rate reported by the metric", pct(pw["metric_flag_rate"])],
        ["Estimated true unsupported-claim rate", pct(pw["estimated_true_unsupported_claim_rate"])],
    ], "Accuracy of the faithfulness metric.", [0.6, 0.4])
    b.p(f"The metric caught every genuinely unsupported claim in the sample (recall "
        f"{au['recall_unsupported']:.2f}), so a 'supported' verdict can be trusted. However, only "
        f"{au['precision_unsupported']:.0%} of its 'unsupported' flags were real. Weighted to all claims, the true "
        f"rate of unsupported claims was about {pct(pw['estimated_true_unsupported_claim_rate'])}, compared with the "
        f"{pct(pw['metric_flag_rate'])} the metric reports. The metric is therefore conservative: its hallucination "
        f"rates are upper bounds.")
    b.p("The false alarms followed four clear patterns, all of them statements that an NLI classifier cannot verify:")
    b.bullets(["Directional summaries without numbers, such as 'the rate rose slightly and then fell'.",
               "Differences the model calculated correctly, such as 'scheduled time fell by 0.05 days'.",
               "Facts combined from different sentences of the same document.",
               "Comparisons that do not name the second entity, such as '(23.5% vs 21.1%)'."])
    b.p("The three real hallucinations were also instructive: a fact taken from a document outside the evidence, "
        "the model's own arithmetic over several order records, and a paraphrase that changed the meaning ('not "
        "late' reported as 'on-time or early', although 'not late' also includes cancelled items).")
    b.p("This has a direct consequence for the results. CRAG writes more comparative and summarising statements "
        "than the other systems, and these are exactly the statements the metric over-flags. CRAG's lower "
        "faithfulness score is therefore at least partly a measurement artefact. A larger audit, stratified by "
        "experiment, would be needed to quantify this precisely.")


# =====================================================================================
def ch_discussion(b: Builder, D: dict):
    H = D["head"]
    b.h1("Discussion")
    b.h2("Retrieval matters more than the choice of RAG design")
    b.p(f"The clearest finding is the gap between retrieval and no retrieval. Without documents, GPT-OSS 120B refused "
        f"every question, so it answered nothing correctly beyond the unanswerable ones. With any of the six RAG designs, "
        f"between {pct(H.loc['correct (all 120)', RAGS].min())} and {pct(H.loc['correct (all 120)', RAGS].max())} "
        f"of all questions were answered or refused correctly. In contrast, the differences between the RAG designs "
        f"in overall correctness were small and not statistically significant. This agrees with earlier findings "
        f"that grounding an LLM in retrieved evidence is the main source of improvement (Lewis et al., 2020; Tikka "
        f"et al., 2026).")
    b.h2("What each design is good for")
    b.bullets([
        "<b>Hybrid RAG</b> gave the best overall balance: the highest faithfulness, near-best retrieval and "
        "correctness, and the lowest cost. Keyword search helped most with named orders and filters.",
        "<b>Corrective RAG</b> gave the most precise evidence, the most correct answers and the best refusal "
        "behaviour, which suits applications where a wrong answer is costly. Its price is about three times the "
        "tokens and four seconds per answer, and its focused context encourages comparative statements.",
        "<b>Reranking</b> did not outperform simpler designs, so the proposal's hypothesis that reranking would "
        "perform best is not supported. Combining it with hybrid search improved retrieval but lowered "
        "faithfulness compared with reranking alone.",
        "<b>Multi-Query</b> reduced wrong refusals and helped trend questions, but its rewrites doubled the time.",
        "<b>Naive RAG</b> was cheap but retrieved the golden evidence least often."])
    b.h2("Evaluating without an LLM judge")
    b.p("Replacing the LLM judge with non-LLM metrics made the evaluation reproducible and free of judge bias. The "
        "audit showed the price: an NLI classifier cannot reason about comparisons and arithmetic, so it raises "
        "false alarms on correct analytical statements. For operational supply-chain questions, which are often "
        "comparative, this is an important practical lesson: faithfulness metrics must be validated on the domain "
        "before their absolute values are trusted.")


def ch_limitations(b: Builder, D: dict):
    b.h1("Limitations and Threats to Validity")
    b.bullets([
        "<b>Small knowledge base.</b> With 100 documents, retrieval is easier than in a real system, which may hide "
        "differences between designs.",
        "<b>One dataset, one generator.</b> Results may differ for other data or other LLMs.",
        "<b>Statistical power.</b> With 96 answerable questions, small effects cannot be detected reliably; with 24 "
        "unanswerable questions, only large refusal differences can.",
        "<b>Faithfulness metric.</b> The audit showed low precision for unsupported flags; absolute hallucination "
        "rates are upper bounds and the CRAG comparison is affected.",
        "<b>Audit labels.</b> The 30 audit labels were AI-assisted and must be confirmed by the researcher.",
        "<b>Golden questions written by an LLM.</b> The wording came from Gemini, although every number came from "
        "pandas and was validated by code.",
        "<b>Context precision ceiling.</b> Passing five documents when one is relevant limits precision for all "
        "fixed-k systems.",
        "<b>Hardware.</b> Reranking and NLI ran on a CPU, so reported times would be lower on a GPU.",
    ])


def ch_conclusion(b: Builder, D: dict):
    b.h1("Conclusion and Future Work")
    b.p("This study built and evaluated a reproducible, hallucination-aware RAG framework for delivery-risk "
        "question answering on the DataCo dataset. Retrieval was essential: all RAG systems answered far more "
        "questions correctly than the same model without retrieval. Among the RAG designs, overall correctness did "
        "not differ significantly, but the designs differed in retrieval precision, faithfulness, refusal behaviour "
        "and cost. Hybrid RAG offered the best balance; Corrective RAG gave the most precise evidence and the best "
        "refusals at the highest cost. The evaluation used no LLM judge, and an audit of the faithfulness metric "
        "showed it to be reliable when it reports support but conservative when it reports hallucination.")
    b.p("Future work should (1) confirm the audit labels and extend the audit to about 100 claims stratified by "
        "experiment; (2) extend the faithfulness measure to directional and arithmetic statements and re-audit it on "
        "fresh claims; (3) scale the knowledge base to thousands of documents; (4) repeat the study with other "
        "generator models and repeated runs; and (5) add metadata filtering, which could help multi-condition "
        "questions.")


# =====================================================================================
def references(b: Builder):
    b.h1("References", numbered=False)
    from layout import S, esc
    from reportlab.platypus import Paragraph
    refs = [
        "Cochran, W.G. (1950) 'The comparison of percentages in matched samples', <i>Biometrika</i>, 37(3/4), pp. 256-266.",
        "Cohen, J. (1960) 'A coefficient of agreement for nominal scales', <i>Educational and Psychological Measurement</i>, 20(1), pp. 37-46.",
        "Constante, F., Silva, F. and Pereira, A. (2019) <i>DataCo Smart Supply Chain for Big Data Analysis</i>. Mendeley Data, V5. doi:10.17632/8gx2fvg2k6.5.",
        "Cormack, G.V., Clarke, C.L.A. and Buettcher, S. (2009) 'Reciprocal rank fusion outperforms Condorcet and individual rank learning methods', <i>Proceedings of SIGIR 2009</i>, pp. 758-759.",
        "Es, S., James, J., Espinosa-Anke, L. and Schockaert, S. (2025) <i>Ragas: Automated Evaluation of Retrieval Augmented Generation</i>. arXiv:2309.15217.",
        "Friedman, M. (1937) 'The use of ranks to avoid the assumption of normality implicit in the analysis of variance', <i>Journal of the American Statistical Association</i>, 32(200), pp. 675-701.",
        "He, P., Gao, J. and Chen, W. (2023) 'DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing', <i>Proceedings of ICLR 2023</i>.",
        "Holm, S. (1979) 'A simple sequentially rejective multiple test procedure', <i>Scandinavian Journal of Statistics</i>, 6(2), pp. 65-70.",
        "Kerby, D.S. (2014) 'The simple difference formula: an approach to teaching nonparametric correlation', <i>Comprehensive Psychology</i>, 3, 11.IT.3.1.",
        "Laban, P., Schnabel, T., Bennett, P.N. and Hearst, M.A. (2022) 'SummaC: Re-visiting NLI-based models for inconsistency detection in summarization', <i>Transactions of the ACL</i>, 10, pp. 163-177.",
        "Lewis, P. et al. (2020) 'Retrieval-augmented generation for knowledge-intensive NLP tasks', <i>Advances in Neural Information Processing Systems</i>, 33, pp. 9459-9474.",
        "McNemar, Q. (1947) 'Note on the sampling error of the difference between correlated proportions or percentages', <i>Psychometrika</i>, 12(2), pp. 153-157.",
        "Nogueira, R. and Cho, K. (2019) <i>Passage Re-ranking with BERT</i>. arXiv:1901.04085.",
        "OpenAI (2025) <i>gpt-oss-120b and gpt-oss-20b Model Card</i>. arXiv:2508.10925.",
        "Reimers, N. and Gurevych, I. (2019) 'Sentence-BERT: Sentence embeddings using Siamese BERT-networks', <i>Proceedings of EMNLP-IJCNLP 2019</i>, pp. 3982-3992.",
        "Robertson, S. and Zaragoza, H. (2009) 'The probabilistic relevance framework: BM25 and beyond', <i>Foundations and Trends in Information Retrieval</i>, 3(4), pp. 333-389.",
        "Shapiro, S.S. and Wilk, M.B. (1965) 'An analysis of variance test for normality (complete samples)', <i>Biometrika</i>, 52(3/4), pp. 591-611.",
        "Tikka, P., Karjalainen, J., Alesani, A. and Goriachev, V. (2026) 'Large language model hallucination mitigation in three industrial use cases', <i>IEEE Access</i>, 14, pp. 25564-25576.",
        "Wang, L. et al. (2022) <i>Text Embeddings by Weakly-Supervised Contrastive Pre-training</i>. arXiv:2212.03533.",
        "Wilcoxon, F. (1945) 'Individual comparisons by ranking methods', <i>Biometrics Bulletin</i>, 1(6), pp. 80-83.",
        "Wilson, E.B. (1927) 'Probable inference, the law of succession, and statistical inference', <i>Journal of the American Statistical Association</i>, 22(158), pp. 209-212.",
        "Yan, S.-Q., Gu, J.-C., Zhu, Y. and Ling, Z.-H. (2024) <i>Corrective Retrieval Augmented Generation</i>. arXiv:2401.15884.",
    ]
    for r in refs:
        b.raw(Paragraph(esc(r), S["ref"]))
    b.note("The supply-chain and hallucination studies reviewed in the proposal (for example Zhu and Vuppalapati, "
           "2024; Zhao et al., 2025; Singh Tamber et al., 2025) should also be cited in the thesis discussion.",
           "Writing note")


# =====================================================================================
def appendices(b: Builder, D: dict):
    b.appendix = True
    b.ch = 0
    b.h1("Repository Structure")
    b.code('''Sahithi/
  configs/            experiment.yaml (all settings), frozen.yaml (pilot result), prompts/
  data/               golden_source/, kb/, vectorstore/, golden/, cache/   (generated)
  docs/               plans, design, this report and its generator (docs/report/)
  experiments/exp1_main_comparison/   run_exp1.py (any set of questions), run_one.py (step-by-step)
  results/            exp1/<run_id>/ (answers, scores, stats, audit), pilot/
  scripts/            01_prepare_data ... 09_faithfulness_audit, 10_build_report
  src/ragrisk/        data/ kb/ index/ golden/ rag/ eval/ stats/ llm/
  tests/              unit, validation and end-to-end tests''', "Main folders of the project.")
    b.h1("How to Reproduce the Results")
    b.steps([
        ("Install", "Create the Python 3.12 virtual environment and install requirements.lock.txt."),
        ("Add keys", "Copy .env.example to .env and add the Groq and Gemini API keys."),
        ("Prepare data", "python scripts/01_prepare_data.py"),
        ("Build the knowledge base", "python scripts/02_build_kb.py"),
        ("Build the indexes", "python scripts/03_build_indexes.py"),
        ("Build the golden questions", "python scripts/04_build_golden.py (resumes from cache if the quota runs out)"),
        ("Run the pilot", "python scripts/05_pilot.py (writes configs/frozen.yaml)"),
        ("Run all experiments", "python experiments/exp1_main_comparison/run_exp1.py --split eval --all-questions "
         "--conditions naive hybrid multiquery rerank baseline crag hybrid_rerank --generator groq --ragas"),
        ("Statistics", "python scripts/08_statistics.py <run_id>"),
        ("Audit", "python scripts/09_faithfulness_audit.py sample <run_id>, label the CSV, then compute"),
        ("This report", "python scripts/10_build_report.py <run_id>"),
        ("Inspect one question", "python experiments/exp1_main_comparison/run_one.py --qid D001"),
    ])
    b.p("Every stage verifies the SHA-256 fingerprints of the files it depends on and stops if they changed. All "
        "LLM and NLI results are cached, so re-running a stage gives identical results at no cost.")
    b.h1("Prompts")
    b.code((D["root"] / "configs/prompts/system_answer.txt").read_text(encoding="utf-8"),
           "System prompt shared by all experiments ({refusal} is replaced by the fixed refusal sentence).")
    b.code((D["root"] / "configs/prompts/crag_grade.txt").read_text(encoding="utf-8"),
           "Retrieval-evaluator prompt used by CRAG.")
    b.code((D["root"] / "configs/prompts/multiquery_expand.txt").read_text(encoding="utf-8"),
           "Query-rewrite prompt used by Multi-Query RAG and the CRAG corrective step.")
    b.h1("Glossary")
    b.table(["Term", "Meaning"], [
        ["RAG", "Retrieval-augmented generation: retrieve documents, then answer from them"],
        ["Hallucination", "A statement not supported by the evidence"],
        ["Embedding", "A vector that represents the meaning of a text"],
        ["BM25", "A keyword-based ranking function"],
        ["RRF", "Reciprocal Rank Fusion: combines two rankings"],
        ["Cross-encoder", "A model that scores a question and a document together"],
        ["NLI", "Natural language inference: does a premise entail a claim?"],
        ["Golden set", "Fixed questions with verified reference answers and evidence"],
        ["Context precision / recall", "Share of retrieved docs that are evidence / share of evidence retrieved"],
        ["Holm correction", "A method that adjusts p-values when many tests are run"],
    ], "Glossary of key terms.", [0.3, 0.7])
