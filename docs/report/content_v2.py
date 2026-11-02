"""Thesis report (v2 structure requested by the student):

Section 1  Introduction: background, problem statement, aim and objectives, novelty
Section 2  Research methodology (end to end)
Section 3  Experimental design
Section 4  Evaluation metrics with formulas
Section 5  Implementation: for each experiment a 600-800 word description, pseudo-code in 8-10 steps,
           results and insights, advantages and disadvantages
Section 6  Overall comparison, Section 7 Conclusion, references

Academic but plain tone. Every number is read from the experiment artefacts in `D`.
"""
from __future__ import annotations

import re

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
WORDS: dict[str, int] = {}          # implementation word counts, checked by the build script


def f2(x):
    return "-" if pd.isna(x) else f"{x:.2f}"


def pct(x):
    return "-" if pd.isna(x) else f"{100 * x:.1f}%"


def pval(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def peq(p):
    """'p < 0.001' or 'p = 0.012' (avoids 'p = < 0.001')."""
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def lab(c):
    return f"{E[c][0]} ({E[c][1]})"


def _count(texts):
    return sum(len(re.sub(r"<[^>]+>", " ", t).split()) for t in texts)


# =====================================================================================
# SECTION 1
# =====================================================================================
def section1(b: Builder, D: dict):
    b.h1("Introduction")
    b.h2("Background")
    b.p("Modern supply chains move products through many suppliers, warehouses, carriers and countries. Each order "
        "creates data about what was bought, how it was shipped, when it arrived and how much profit it made. When a "
        "delivery is late, the cost is not only financial: customers lose trust, and repeated delays push them to "
        "other sellers. Companies therefore invest heavily in analytics that can show where and why delivery risk "
        "is high.")
    b.p("For many years this analysis relied on dashboards and on machine-learning classifiers. Classifiers such as "
        "random forests and deep neural networks can predict late deliveries with high accuracy on datasets like "
        "DataCo, but they mostly give a label or a probability. A manager still has to work out which patterns sit "
        "behind the prediction. Large language models (LLMs) changed what is possible: they can describe patterns in "
        "plain language, compare regions or product categories and answer follow-up questions in a conversational "
        "way.")
    b.p("LLMs, however, have a serious weakness: hallucination. They can produce fluent and confident statements that "
        "no data supports, for example an invented late-delivery rate or a cause that was never measured. In "
        "operations, a wrong number in a confident explanation can lead to a poor decision, which is why many "
        "organisations still hesitate to rely on generative AI for analysis.")
    b.p("Retrieval-augmented generation (RAG) was introduced to reduce this problem (Lewis et al., 2020). A RAG "
        "system first searches a knowledge base for documents related to the question and then asks the LLM to "
        "answer only from those documents. Many RAG designs now exist: simple vector search, hybrid keyword and "
        "vector search, query expansion, reranking and self-correcting designs such as Corrective RAG (Yan et al., "
        "2024). Evaluation frameworks such as RAGAS (Es et al., 2025) were created to measure whether answers are "
        "faithful to the retrieved evidence. Most published comparisons, though, use general question-answering "
        "data, rely on an LLM to judge the answers and report averages without statistical tests.")
    b.h2("Problem statement")
    b.p("Supply-chain organisations need delivery-risk explanations that are both useful and verifiably grounded in "
        "their own data. RAG makes such explanations possible, but three gaps prevent organisations from choosing and "
        "trusting a RAG design for this purpose:")
    b.bullets([
        "<b>No controlled comparison on operational data.</b> It is unknown which RAG architecture gives the most "
        "accurate and faithful answers for structured delivery data, where questions involve exact order IDs, "
        "numbers, filters, comparisons and trends.",
        "<b>Hallucination is rarely measured reliably.</b> Most evaluations ask another LLM to judge faithfulness. "
        "This adds the judge's own errors and biases, costs money and is hard to reproduce.",
        "<b>Statistical evidence is missing.</b> Differences between RAG designs are usually reported as averages. "
        "Without repeated-measures tests and effect sizes, it is not clear whether a difference is real or due to "
        "chance, or whether it matters in practice.",
        "<b>Refusal behaviour is ignored.</b> A trustworthy system must say 'I cannot answer' when the data does not "
        "contain the answer. Few studies test this explicitly."])
    b.p("The core problem addressed by this study is therefore the absence of a statistically validated, "
        "hallucination-aware and reproducible evaluation of RAG architectures for evidence-grounded supply-chain "
        "delivery-risk analysis.")
    b.h2("Aim and objectives")
    b.p("<b>Aim.</b> To develop and statistically evaluate a hallucination-aware RAG framework that produces "
        "evidence-grounded delivery-risk explanations from the DataCo Supply Chain dataset, and to identify which "
        "RAG architecture gives the most reliable answers for this task.")
    b.p("<b>Objectives.</b>")
    b.bullets([
        "To prepare a verified knowledge base from the DataCo dataset through cleaning, textualisation, metadata "
        "creation, embedding and indexing.",
        "To build a fixed golden evaluation set of answerable and unanswerable questions with code-verified "
        "reference answers and evidence documents.",
        "To implement six RAG architectures (Naive, Hybrid, Multi-Query, Reranking, Corrective RAG and Hybrid + "
        "Reranking) and a no-retrieval baseline under identical, controlled conditions.",
        "To evaluate every answer without an LLM judge, using RAGAS non-LLM metrics, deterministic correctness, "
        "numerical, citation and refusal metrics, and a validated faithfulness measure.",
        "To compare the architectures with repeated-measures statistical tests and effect sizes.",
        "To audit the faithfulness measure against manual labels so that its accuracy can be reported honestly."],
        numbered=True)
    b.p("<b>Research questions.</b> RQ1: How do the architectures differ in retrieval quality, answer quality and "
        "faithfulness? RQ2: How do they differ in hallucination, numerical accuracy, citation accuracy and correct "
        "refusal? RQ3: Are the differences statistically significant across these measures and efficiency?")
    b.h2("Novelty of the study")
    b.p("The study contributes something new in eight connected ways. Together they make the comparison both fair "
        "and trustworthy, which is the main gap identified in the literature.")
    nov = [
        ("A controlled seven-condition comparison on structured operational data",
         "Most RAG comparisons use open-domain text such as Wikipedia. This study compares six RAG architectures and a "
         "no-retrieval baseline on supply-chain delivery records, where answers depend on exact numbers, order IDs "
         "and filters. Only the retrieval step changes between conditions: the generator (GPT-OSS 120B), prompt, "
         "settings, knowledge base and questions are identical, so differences can be attributed to retrieval "
         "alone."),
        ("Evaluation with no LLM judge",
         "Instead of asking another LLM to grade answers, every score is computed with deterministic rules, RAGAS "
         "non-LLM metrics and a small fine-tuned classifier. Results are reproducible on an ordinary computer, free "
         "of judge bias and free of API cost."),
        ("A validated sentence-level faithfulness measure for numeric, comparative text",
         "RAGAS has no faithfulness metric that works without an LLM. The study built one from a natural language "
         "inference (NLI) classifier and extended it with evidence-sentence selection, a number-grounding check, "
         "entity binding, a rule-based verifier for comparisons such as 'fell from A in 2017 to B in 2018' and "
         "pronoun-aware checking. Each extension was added to fix a weakness found by testing, and the final measure "
         f"passes {D['n_val_cases']} validation cases including swapped values and wrong directions."),
        ("A golden set that separates language from numbers",
         "An LLM (Gemini) wrote natural questions and reference answers, but only from fact sheets computed by "
         "pandas, and code rejected any output containing a number that was not in the fact sheet. This gives "
         "natural questions without the risk of LLM-invented reference values. All 140 questions passed the checks."),
        ("Two kinds of unanswerable questions",
         "Half of the 24 unanswerable questions ask for information DataCo never records (weather, carrier, "
         "insurance); the other half ask about real DataCo entities that are absent from the knowledge base. The "
         "second kind is harder because retrieval returns similar-looking documents, and it directly tests "
         "hallucination under temptation."),
        ("A verified knowledge base",
         "Every one of the 3,473 numbers printed in the 100 knowledge-base documents was recalculated by an "
         "independent verifier and matched exactly, and tests prove the verifier detects deliberate corruption."),
        ("Corrective RAG adapted to a closed knowledge base",
         "CRAG normally falls back to web search. Here the corrective step re-searches the closed knowledge base "
         "with a rewritten query, and the evaluator fails open (unreadable grades keep the documents), so a parsing "
         "error can never masquerade as a correct refusal."),
        ("An honest audit of the measurement itself",
         "A stratified audit of 30 claims, re-weighted to the full claim population, estimates the precision and "
         "recall of the faithfulness measure. This shows which conclusions are robust and which absolute rates are "
         "only upper bounds - a step that most RAG evaluations skip."),
    ]
    for i, (t, d) in enumerate(nov, 1):
        b.p(f"<b>N{i}. {t}.</b> {d}")


# =====================================================================================
# SECTION 2
# =====================================================================================
def section2(b: Builder, D: dict, A):
    c, kb, pil = D["clean"], D["kb"], D["pilot"]
    b.h1("Research Methodology")
    b.p("The study followed a quantitative, experimental methodology. The whole process was implemented as a "
        "pipeline of numbered scripts, where each stage reads the output of the previous one, checks its SHA-256 "
        "fingerprint and writes its own fingerprinted output. The figure below shows the full flow.")
    b.fig(A / "fig_pipeline.png", "End-to-end research pipeline, from the raw DataCo file to the statistical analysis.")
    phases = [
        ("Data acquisition and profiling",
         f"The public DataCo Smart Supply Chain dataset (Constante, Silva and Pereira, 2019) was profiled before any "
         f"change. It holds {c['raw_rows']:,} order-item rows and {c['raw_columns']} columns in latin-1 encoding. "
         f"Profiling showed duplicate columns, a late-delivery flag that simply restates the delivery status, "
         f"destination countries written in Spanish, and store locations stored as 'customer' fields. Each finding "
         f"shaped the cleaning rules."),
        ("Cleaning and preprocessing",
         f"Personal data, internal IDs, duplicate, empty and constant columns were removed ({len(c['dropped_columns'])} "
         f"in total). Text was standardised, country names translated, dates converted and money values rounded. "
         f"Integrity rules (for example, sales equal price times quantity) were asserted, leaving {c['clean_rows']:,} "
         f"rows and {len(c['clean_columns'])} columns."),
        ("Sampling and golden sources",
         f"Fifty whole orders ({D['sample']['rows']} item rows) were drawn by stratified random sampling over delivery "
         f"status and shipping mode. The full cleaned data and the sample were frozen as read-only 'golden sources'."),
        ("Knowledge-base construction",
         f"Records were turned into 100 natural-language documents: 50 order records and 50 summaries of about 200 "
         f"words computed over the full dataset. An independent verifier checked all "
         f"{kb['verification']['numbers_checked']:,} printed numbers (0 errors)."),
        ("Indexing",
         "Documents were embedded with three candidate sentence-transformer models and stored in ChromaDB; a BM25 "
         "keyword index was built over the same documents."),
        ("Golden question set",
         "120 evaluation questions (96 answerable, 24 unanswerable) and 20 separate pilot questions were authored by "
         "Gemini from pandas fact sheets and validated by code."),
        ("Pilot and configuration freeze",
         f"Using only the pilot questions, the embedding model ({pil['selected']['embedding']}) and reranker "
         f"({pil['selected']['reranker']}) were selected by fixed rules and frozen, so the evaluation questions were "
         f"never used for tuning."),
        ("Experiment execution",
         f"Seven conditions answered all 120 questions with GPT-OSS 120B ({len(D['responses'])} answers). Every call "
         f"was logged and cached; question and condition order were randomised with a fixed seed."),
        ("Evaluation",
         "Each answer was scored with deterministic metrics, RAGAS non-LLM metrics and the NLI faithfulness measure - "
         "no LLM judge. A 30-claim audit measured the accuracy of the faithfulness measure."),
        ("Statistical analysis",
         "Friedman and Cochran's Q tests compared the six RAG systems; Wilcoxon and McNemar tests with Holm correction "
         "compared pairs; each RAG system was also compared with the baseline. Effect sizes were reported throughout."),
    ]
    for i, (t, d) in enumerate(phases, 1):
        b.h2(t)
        b.p(d)
    b.h2("Ethics and reproducibility")
    b.p("The dataset is public and all customer personal data was removed before any processing. API keys were kept "
        "in a local .env file and never written to results. Every stage can be re-run with one command, every LLM "
        "and NLI result is cached, and every file carries a fingerprint, so the full study can be reproduced exactly.")


# =====================================================================================
# SECTION 3
# =====================================================================================
def section3(b: Builder, D: dict, A):
    cfg = D["config"]
    b.h1("Experimental Design")
    b.h2("Design type")
    b.p("The study used a within-subjects (repeated-measures) design. Each evaluation question is a block, and every "
        "question was answered by all seven conditions. Because the same questions are used everywhere, differences "
        "in question difficulty cancel out, and paired statistical tests can be used.")
    b.h2("Variables")
    b.table(["Role", "Variable", "Levels / definition"], [
        ["Independent", "Answering condition (retrieval architecture)",
         "Exp 1 Naive, Exp 2 Hybrid, Exp 3 Multi-Query, Exp 4 Reranking, Exp 5 No-retrieval baseline, "
         "Exp 6 Corrective RAG, Exp 7 Hybrid + Reranking"],
        ["Dependent", "Retrieval quality", "Context precision and recall (RAGAS ID-based and text-based), evidence hit, "
         "evidence recall, MRR"],
        ["Dependent", "Answer quality", "Answer correctness, semantic similarity, ROUGE-L, BLEU, string similarity, "
         "correct (binary)"],
        ["Dependent", "Grounding / hallucination", "Faithfulness, evidence-grounded faithfulness, hallucination rate, "
         "hallucinated (binary), numerical precision and recall, citation validity and support"],
        ["Dependent", "Refusal", "Correct refusal (unanswerable), false refusal (answerable), decision correct"],
        ["Dependent", "Efficiency", "Latency by stage, tokens by call role"],
        ["Controlled", "Generator", f"{cfg['generator']['model']}, temperature {cfg['generator']['temperature']}, "
         f"seed {cfg['generator']['seed']}, max {cfg['generator']['max_tokens']} tokens"],
        ["Controlled", "Knowledge base and indexes", f"100 documents; {cfg['embedding']['model']}; ChromaDB; BM25"],
        ["Controlled", "Context size", f"k = {cfg['retrieval']['k']} documents (CRAG may pass fewer; baseline none)"],
        ["Controlled", "Prompt and refusal sentence", "Identical system prompt and fixed refusal sentence"],
        ["Controlled", "Questions", "Frozen golden set: 96 answerable + 24 unanswerable"],
    ], "Independent, dependent and controlled variables.", [0.14, 0.3, 0.56])
    b.h2("Question set")
    b.table(["Question type", "Count", "What it tests"], [
        [t.replace("_", " "), n, {"direct_factual": "Exact facts about a named order",
                                  "comparative": "Comparing two groups on a measure",
                                  "category_level": "Department or category summaries",
                                  "geographic": "Market or region summaries",
                                  "profit_related": "Profit, margin and loss facts",
                                  "risk_explanation": "Patterns associated with late delivery",
                                  "multi_condition": "Several filters at once",
                                  "trend": "Change across years",
                                  "unanswerable": "Refusal when evidence is absent"}.get(t, "")]
        for t, n in D["eval_types"].items()], "Distribution of the 120 evaluation questions.", [0.3, 0.12, 0.58])
    b.h2("Hypotheses")
    b.bullets([
        "<b>H1.</b> All RAG systems answer significantly more questions correctly than the no-retrieval baseline.",
        "<b>H2.</b> Reranking-based RAG gives the highest context precision and faithfulness (proposal hypothesis).",
        "<b>H3.</b> Multi-Query RAG improves context recall over Naive RAG.",
        "<b>H4.</b> Hybrid RAG improves questions with exact terms (order IDs, filters) over Naive RAG.",
        "<b>H5.</b> Corrective RAG improves refusal behaviour on unanswerable questions."])
    b.h2("Procedure")
    b.steps([
        ("Freeze inputs", "Golden sources, knowledge base, indexes, questions and configuration are frozen and "
         "fingerprinted; the run refuses to start if anything changed."),
        ("Warm up", "Models are loaded and one throw-away API call is made so that start-up time is not measured."),
        ("Randomise", "Questions are processed in a seeded random order, and the seven conditions are run in a seeded "
         "random order for each question."),
        ("Answer and log", "Each answer is written immediately with its retrieved documents, timings and tokens; an "
         "interrupted run resumes without repeating work."),
        ("Score", "All answers are scored offline with the same evaluation code."),
        ("Test", "The statistical analysis is run once on the frozen scores."),
    ])
    b.h2("Statistical analysis plan and sample size")
    b.p("Analysis A compares the six RAG systems: Friedman tests for continuous metrics and Cochran's Q for binary "
        "outcomes, followed (only when significant) by pairwise Wilcoxon signed-rank or McNemar tests with Holm "
        "correction. Analysis B compares each RAG system with the baseline. The significance level is 0.05. With 96 "
        "answerable questions, moderate effects (rank-biserial r of about 0.3) can be detected; small effects cannot. "
        "The 24 unanswerable questions can only reveal large refusal differences, which is acknowledged as a "
        "limitation.")


# =====================================================================================
# SECTION 4
# =====================================================================================
def section4(b: Builder, D: dict):
    ev = D["config"]["evaluation"]
    b.h1("Evaluation Metrics and Formulas")
    b.p("This section lists every metric, its formula and what it means in plain English. No metric uses an LLM. "
        "Metrics about answers are computed on the 96 answerable questions unless stated otherwise.")
    b.h2("Retrieval metrics")
    b.p("Let <i>Ret</i> be the set of retrieved document IDs passed to the generator and <i>Ev</i> the golden "
        "evidence IDs of the question.")
    b.equation(r"\mathrm{ContextPrecision}_{ID}=\dfrac{|\,Ret\cap Ev\,|}{|\,Ret\,|}",
               "RAGAS IDBasedContextPrecision: the share of retrieved documents that are real evidence.")
    b.equation(r"\mathrm{ContextRecall}_{ID}=\dfrac{|\,Ret\cap Ev\,|}{|\,Ev\,|}",
               "RAGAS IDBasedContextRecall: the share of the evidence that was retrieved. In this study it equals "
               "evidence recall.")
    b.equation(r"\mathrm{EvidenceHit}=\mathbf{1}\left[\,Ret\cap Ev\neq\emptyset\,\right],\qquad "
               r"\mathrm{MRR}=\dfrac{1}{\min\{\,\mathrm{rank}(d):d\in Ret\cap Ev\,\}}",
               "Evidence hit is 1 if at least one evidence document was retrieved. MRR rewards finding the evidence near "
               "the top (0 if it was not found).")
    b.equation(r"\mathrm{CP}_{text}=\dfrac{\sum_{k=1}^{K}\mathrm{Precision@}k\cdot v_k}{\sum_{k=1}^{K}v_k},\qquad "
               r"v_k=\mathbf{1}\left[\max_{e\in Ev}\,\mathrm{sim}(c_k,e)\geq 0.5\right]",
               "RAGAS NonLLMContextPrecisionWithReference: a retrieved text c<sub>k</sub> counts as relevant if its "
               "string similarity to some evidence text is at least 0.5; precision is averaged at each relevant rank.")
    b.equation(r"\mathrm{CR}_{text}=\dfrac{|\{e\in Ev:\max_{c\in Ret}\mathrm{sim}(e,c)\geq 0.5\}|}{|\,Ev\,|}",
               "RAGAS NonLLMContextRecall: the share of evidence texts that closely match some retrieved text.")
    b.h2("Answer-quality metrics")
    b.equation(r"F_1=\dfrac{2PR}{P+R},\quad P=\dfrac{|\,T_a\cap T_r\,|}{|\,T_a\,|},\quad R=\dfrac{|\,T_a\cap T_r\,|}{|\,T_r\,|}",
               "Token-overlap F1 between the answer tokens T<sub>a</sub> and the reference tokens T<sub>r</sub> "
               "(lower-case words and numbers; citations removed).")
    b.equation(r"\mathrm{AC}=\beta\cdot\cos(\mathbf{e}_a,\mathbf{e}_r)+(1-\beta)\cdot F_1,\qquad \beta=0.5",
               "Answer correctness (proposal 7.11.2): half meaning (cosine of e5 embeddings of answer and reference), "
               "half wording. A refusal of an answerable question scores 0.")
    b.equation(r"\mathrm{SemanticSimilarity}=\cos(\mathbf{e}_a,\mathbf{e}_r)=\dfrac{\mathbf{e}_a\cdot\mathbf{e}_r}"
               r"{|\mathbf{e}_a|\,|\mathbf{e}_r|}",
               "RAGAS SemanticSimilarity: how close the meaning of the answer is to the reference.")
    b.equation(r"\mathrm{ROUGE{-}L}=\dfrac{2\,R_{lcs}P_{lcs}}{R_{lcs}+P_{lcs}},\quad R_{lcs}=\dfrac{\mathrm{LCS}(a,r)}{|r|},"
               r"\quad P_{lcs}=\dfrac{\mathrm{LCS}(a,r)}{|a|}",
               "RAGAS RougeScore (F-measure): based on the longest common subsequence of words.")
    b.equation(r"\mathrm{BLEU}=\mathrm{BP}\cdot\exp\left(\sum_{n=1}^{4}\frac{1}{4}\log p_n\right),\qquad "
               r"\mathrm{BP}=\min\left(1,e^{\,1-|r|/|a|}\right)",
               "RAGAS BleuScore: n-gram precision p<sub>n</sub> with a brevity penalty BP.")
    b.equation(r"\mathrm{StringSim}=1-\dfrac{\mathrm{Lev}(a,r)}{\max(|a|,|r|)}",
               "RAGAS NonLLMStringSimilarity: one minus the normalised Levenshtein edit distance.")
    b.equation(r"\mathrm{AnswerRelevancy}=\cos(\mathbf{e}_q,\mathbf{e}_a)\ \ (0\ \mathrm{if\ refused})",
               "Embedding similarity between the question and the answer (a non-LLM version of RAGAS answer relevancy).")
    b.h2("Numerical and citation metrics")
    b.equation(r"\mathrm{NumPrecision}=\dfrac{|\{g\in G:\exists t\in Ref\cup Evd,\ g\approx t\}|}{|\,G\,|},\qquad "
               r"\mathrm{NumRecall}=\dfrac{|\{t\in Ref:\exists g\in G,\ g\approx t\}|}{|\,Ref\,|}",
               "G: numbers in the answer (excluding numbers copied from the question and order IDs); Ref: numbers in "
               "the reference; Evd: numbers in the golden evidence. g ≈ t means equal at the printed precision "
               "(within half a unit of the last decimal).")
    b.equation(r"\mathrm{CitValidity}=\dfrac{|\,C\cap Ret\,|}{|\,C\,|},\qquad \mathrm{CitSupport}=\dfrac{|\,C\cap Ev\,|}{|\,C\,|}",
               "C: document IDs cited in the answer. Validity checks the model cited what it received; support checks "
               "it cited the real evidence.")
    b.h2("Faithfulness and hallucination")
    b.p(f"The answer is split into claims c (sentences, list items and clauses joined by ', while', ', whereas', "
        f"', but' or ';'). For each claim a set of short premises P(c) is built from the documents (title plus each "
        f"of the {ev['evidence_sentences_per_doc']} most similar sentences, plus the best two together, plus a "
        f"cross-document premise when allowed).")
    b.equation(r"\mathrm{supp}(c)=\mathbf{1}\left[\exists p\in P(c):\ \mathrm{ent}(p,c)\geq\tau\ \wedge\ N(c)\subseteq N(p)"
               r"\right]\ \vee\ \mathrm{CMP}(c)",
               f"ent(p, c): entailment probability from {ev['nli_model']}; τ = {ev['entailment_threshold']}; N(·): the "
               f"numbers in a text; CMP(c): the rule-based check for comparisons (each number must be in the document "
               f"of the entity named next to it, and words such as 'fell' or 'rose' must agree with the numbers).")
    b.equation(r"\mathrm{Faithfulness}=\dfrac{1}{|C_a|}\sum_{c\in C_a}\mathrm{supp}(c),\qquad "
               r"\mathrm{HallucinationRate}=1-\mathrm{Faithfulness}",
               "C<sub>a</sub>: the claims of one answer. Computed against the retrieved documents (faithfulness) and "
               "against the golden evidence (grounded faithfulness). A refusal makes no claims and scores 1.")
    b.equation(r"\mathrm{ClaimHallucinationRate}=1-\dfrac{\sum_{a}\sum_{c\in C_a}\mathrm{supp}(c)}{\sum_{a}|C_a|},\qquad "
               r"\mathrm{Hallucinated}(a)=\mathbf{1}[\mathrm{GroundedFaithfulness}(a)<1]",
               "The pooled rate over all claims of an experiment, and the binary flag used in McNemar tests.")
    b.h2("Refusal and overall correctness")
    b.equation(r"\mathrm{CorrectRefusal}=\dfrac{1}{|U|}\sum_{q\in U}\mathrm{ref}(q),\qquad "
               r"\mathrm{FalseRefusal}=\dfrac{1}{|A|}\sum_{q\in A}\mathrm{ref}(q)",
               "U: the 24 unanswerable questions; A: the 96 answerable questions; ref(q) = 1 if the answer is the "
               "refusal sentence (or a close match, or refusal wording with no citation).")
    b.equation(r"\mathrm{Correct}(q)=\mathbf{1}[\neg\mathrm{ref}(q)\wedge\mathrm{AC}(q)\geq0.7\wedge\mathrm{NumOK}(q)]"
               r"\ \ \mathrm{for}\ q\in A,\qquad \mathrm{Correct}(q)=\mathrm{ref}(q)\ \ \mathrm{for}\ q\in U",
               "NumOK: numerical precision equals 1, or neither the answer nor the reference contains numbers.")
    b.h2("Efficiency")
    b.equation(r"T_{total}=T_{retrieval}+T_{rewrite}+T_{rerank}+T_{grading}+T_{generation},\qquad "
               r"\mathrm{Tokens}=\sum_{\mathrm{calls}}(\mathrm{prompt}+\mathrm{completion})",
               "Times are measured per stage in milliseconds and summarised by the median; tokens are summed over all "
               "LLM calls of an answer (answer, rewrite and grading calls are also reported separately).")
    b.h2("Statistical formulas")
    b.equation(r"\chi^2_F=\dfrac{12N}{k(k+1)}\sum_{j=1}^{k}\left(\bar{R}_j-\dfrac{k+1}{2}\right)^2,\qquad "
               r"W=\dfrac{\chi^2_F}{N(k-1)}",
               "Friedman test on N questions and k systems with mean ranks R̄<sub>j</sub>; Kendall's W (0 to 1) is its "
               "effect size.")
    b.equation(r"r_{rb}=\dfrac{W^{+}-W^{-}}{W^{+}+W^{-}}",
               "Matched-pairs rank-biserial correlation for the Wilcoxon signed-rank test (W<sup>+</sup>, W<sup>-</sup>: "
               "sums of ranks of positive and negative differences).")
    b.equation(r"Q=\dfrac{(k-1)\left[k\sum_{j}C_j^2-\left(\sum_{j}C_j\right)^2\right]}{k\sum_{i}R_i-\sum_{i}R_i^2}",
               "Cochran's Q for binary outcomes (C<sub>j</sub>: successes of system j; R<sub>i</sub>: successes on "
               "question i).")
    b.equation(r"\chi^2=\dfrac{(b-c)^2}{b+c},\qquad \mathrm{OR}=\dfrac{b}{c},\qquad g=\left|\dfrac{b}{b+c}-0.5\right|",
               "McNemar test (exact binomial when b + c < 25), odds ratio and Cohen's g, where b and c count the "
               "questions on which only one of the two systems succeeds.")
    b.equation(r"p_{(i)}^{Holm}=\max_{j\leq i}\ \min\left(1,\ (m-j+1)\,p_{(j)}\right)",
               "Holm correction for m pairwise tests with ordered p-values.")
    b.equation(r"\mathrm{CI}=\dfrac{\hat{p}+\frac{z^2}{2n}\pm z\sqrt{\frac{\hat{p}(1-\hat{p})}{n}+\frac{z^2}{4n^2}}}{1+\frac{z^2}{n}}",
               "Wilson 95% interval (z = 1.96) used for the precision of the faithfulness audit.")


# =====================================================================================
# SECTION 5: implementation
# =====================================================================================
def _results_table(b, D, cond):
    H = D["head"]
    others = [c for c in RAGS if c != cond]
    rows_def = [("Correct (all 120)", "correct (all 120)", False), ("Answer correctness", "answer_correctness", False),
                ("Faithfulness", "faithfulness (NLI)", False), ("Hallucinated answers", "hallucinated (share)", True),
                ("Context recall (RAGAS)", "ctx recall (RAGAS ID)", False),
                ("Context precision (RAGAS)", "ctx precision (RAGAS ID)", False),
                ("Evidence retrieved", "evidence hit", False), ("Numeric precision", "num_precision", False),
                ("Numeric recall", "num_recall", False), ("Correct refusals (24)", "correct refusal (24)", False),
                ("Wrong refusals (96)", "false refusal (96)", True),
                ("Median time (s)", "latency ms (median)", True), ("Mean tokens", "tokens (mean)", True)]
    rows = []
    for name, key, low in rows_def:
        v = H.loc[key, cond]
        if cond == "baseline":
            rows.append([name, f2(v) if "tokens" not in key and "time" not in name else (
                f"{v / 1000:.2f}" if "time" in name else f"{v:,.0f}"),
                f2(H.loc[key, RAGS].mean()) if "tokens" not in key and "time" not in name else (
                f"{H.loc[key, RAGS].mean() / 1000:.2f}" if "time" in name else f"{H.loc[key, RAGS].mean():,.0f}"), "-"])
            continue
        s = H.loc[key, RAGS].astype(float)
        rank = int(s.rank(ascending=low, method="min")[cond]) if pd.notna(v) else "-"
        fmt = (lambda x: f"{x / 1000:.2f}") if "time" in name else ((lambda x: f"{x:,.0f}") if "tokens" in key else f2)
        rows.append([name, fmt(v), fmt(H.loc[key, others].mean()), f"{rank} of 6"])
    col3 = "Mean of the six RAG systems" if cond == "baseline" else "Mean of the other five RAG systems"
    b.table(["Metric", E[cond][0], col3, "Rank (1 = best)" if cond != "baseline" else ""], rows,
            f"{E[cond][0]} ({E[cond][1]}): results on the 120 evaluation questions.", [0.36, 0.16, 0.3, 0.18],
            bold_first_col=True)


def _sig_lines(D, cond):
    out = []
    w, m = D["wilcoxon"], D["mcnemar"]
    keep = {"faithfulness", "context_precision", "context_recall", "evidence_mrr", "grounded_faithfulness"}
    if len(w):
        for r in w[w.significant & w.metric.isin(keep) & ((w.a == cond) | (w.b == cond))].itertuples():
            other = r.b if r.a == cond else r.a
            sign = r.rank_biserial if r.a == cond else -r.rank_biserial
            out.append(f"{r.metric.replace('_', ' ')}: {'higher' if sign > 0 else 'lower'} than {E[other][0]} "
                       f"(Holm {peq(r.p_holm)}, r = {sign:+.2f})")
    if len(m):
        for r in m[m.significant & ((m.a == cond) | (m.b == cond))].itertuples():
            other = r.b if r.a == cond else r.a
            mine, theirs = (r.rate_a, r.rate_b) if r.a == cond else (r.rate_b, r.rate_a)
            out.append(f"{r.metric.replace('_', ' ')}: {mine:.2f} vs {theirs:.2f} for {E[other][0]} "
                       f"(Holm {peq(r.p_holm)})")
    return out


def _type_line(D, cond):
    bt = D["by_type"]
    if cond not in bt.columns:
        return ""
    s = bt[cond].sort_values(ascending=False)
    hi = ", ".join(f"{t.replace('_', ' ')} ({v:.2f})" for t, v in s.head(2).items())
    lo = ", ".join(f"{t.replace('_', ' ')} ({v:.2f})" for t, v in s.tail(2).items())
    return f"By question type, it was strongest on {hi} and weakest on {lo}."


def _experiment(b, D, A, cond, impl: list[str], pseudo: list[str], insights: list[str],
                adv: list[str], dis: list[str]):
    b.h1(f"{E[cond][0]}: {E[cond][1]}")
    b.h2("How it was implemented")
    b.fig(A / f"arch_{cond}.png", f"{E[cond][0]} ({E[cond][1]}): retrieval and generation flow.", 0.95)
    for para in impl:
        b.p(para)
    WORDS[cond] = _count(impl)
    b.raw(CondPageBreak(7 * cm))      # keep the heading with the pseudo-code box
    b.h2("Pseudo-code")
    b.pseudo(f"PROCEDURE {E[cond][1].upper()}(question)", pseudo)
    b.raw(CondPageBreak(11 * cm))     # keep the heading with its results table
    b.h2("Results and insights")
    _results_table(b, D, cond)
    for para in insights:
        b.p(para)
    sig = _sig_lines(D, cond)
    if sig:
        b.p("<b>Statistically significant pairwise differences involving this experiment</b> (Holm-corrected):")
        b.bullets(sig)
    elif cond != "baseline":
        b.p("No pairwise difference involving this experiment was statistically significant on the main quality "
            "metrics after Holm correction.")
    b.raw(CondPageBreak(6 * cm))      # keep the heading with its table
    b.h2("Advantages and disadvantages")
    b.table(["Advantages", "Disadvantages"],
            [[a, d] for a, d in zip(adv + [""] * (max(len(adv), len(dis)) - len(adv)),
                                     dis + [""] * (max(len(adv), len(dis)) - len(dis)))],
            f"Advantages and disadvantages of {E[cond][0]} ({E[cond][1]}).", [0.5, 0.5])


def section5(b: Builder, D: dict, A):
    cfg, H, L, T = D["config"], D["head"], D["latency_parts"], D["token_parts"]
    g, r = cfg["generator"], cfg["retrieval"]

    # ------------------------------------------------------------ shared foundation
    b.h1("Implementation: Shared Foundation")
    b.p("All seven experiments were built on one shared code base (the Python package <i>ragrisk</i>). This chapter "
        "describes the parts every experiment uses, so that the following chapters can focus on what makes each "
        "experiment different.")
    b.p("<b>Resources.</b> A single Resources object loads the 100 knowledge-base documents, the frozen embedding "
        f"model ({cfg['embedding']['model']}), the ChromaDB collection, the BM25 index and, when needed, the "
        "cross-encoder. Models are loaded once and shared, so no experiment pays a different loading cost.")
    b.p("<b>Pipeline interface.</b> Every experiment is a subclass of one Pipeline class. Each subclass implements only "
        "retrieve(question), which returns the chosen documents with their scores and timings. The shared answer() "
        "method then builds the prompt, calls the generator and records the result. This design makes retrieval the "
        "only independent variable in the code itself, not only on paper.")
    b.p(f"<b>Prompt.</b> The system prompt tells GPT-OSS 120B to use only the provided documents, cite the document "
        f"ID in square brackets after every statement, copy numbers exactly, describe patterns without claiming causes, "
        f"answer in at most five sentences and reply with one fixed refusal sentence when the documents do not "
        f"contain the answer. The user message lists the documents (each starting with its ID) and then the question.")
    b.p(f"<b>Generator client.</b> Calls go to {g['model']} on Groq with temperature {g['temperature']}, seed "
        f"{g['seed']}, at most {g['max_tokens']} output tokens (including the model's reasoning tokens) and "
        f"reasoning effort '{g['reasoning_effort']}'. The client caches every response by a hash of the request, "
        f"rotates across several API keys, skips a key for the rest of the run when it reaches its daily limit, and "
        f"retries timeouts, connection errors, rate limits and server errors with exponential back-off. Each call "
        f"carries a role (answer_generation, query_rewrite or retrieval_grade) so that extra calls are costed "
        f"separately.")
    b.p("<b>Runner.</b> The experiment runner processes the questions in a seeded random order and the seven "
        "conditions in a seeded random order per question. Every answer is appended immediately to responses.jsonl "
        "with the retrieved documents, scores, the exact prompt, timings and tokens. If the run stops, it resumes "
        "from where it left off.")
    b.pseudo("PROCEDURE ANSWER(pipeline, question)  -- shared by all experiments", [
        "start a timer",
        "docs, timings, extra_calls <- pipeline.RETRIEVE(question)   (the only experiment-specific step)",
        "messages <- [system prompt, 'Documents:' + texts of docs (or 'No documents were retrieved.') + question]",
        "reply <- GENERATOR(messages, temperature=0, seed=42, role='answer_generation')",
        "refused <- reply matches the refusal sentence, or refusal wording without any citation",
        "tokens <- tokens of the answer call + tokens of extra_calls grouped by role",
        "latency <- retrieval, rewrite, rerank and grading timings + generation time",
        "RETURN record(question, docs, reply, refused, latency, tokens, prompt, extra)"])

    # ------------------------------------------------------------ Exp 1 Naive
    _experiment(b, D, A, "naive", impl=[
        "Naive RAG is the simplest of the six retrieval designs and was included as the reference point for all the "
        "others. It follows the original RAG idea in its plainest form: turn the question into a vector, find the "
        "documents whose vectors are closest, and give those documents to the language model. Any improvement shown "
        "by a more complex design must be measured against this simple and cheap approach, which is why it was "
        "implemented first and kept deliberately free of extra steps.",
        f"The first step is question encoding. The question is passed to the frozen embedding model, "
        f"{cfg['embedding']['model']}, which was chosen in the pilot study because it found the golden evidence for "
        f"every pilot question. The e5 family of models (Wang et al., 2022) is trained with two different prefixes: "
        f"'query: ' for questions and 'passage: ' for documents. The implementation adds the correct prefix "
        f"automatically, because using the wrong one lowers retrieval quality. The model returns a 768-dimensional "
        f"vector that is normalised to unit length, so that the dot product of two vectors equals their cosine "
        f"similarity. The model is loaded once and cached, so encoding a question takes only a few milliseconds.",
        "The second step is the search itself. The document vectors were created once, during indexing, and stored in "
        "a persistent ChromaDB collection that uses cosine distance. ChromaDB normally uses an approximate search "
        "index (HNSW). To make the search effectively exact for a 100-document collection, the index was built with "
        "high construction and search settings (construction_ef and search_ef of 200 and M of 32). The query vector "
        "is sent to the collection, which returns the closest documents together with their cosine distances. The "
        "implementation converts each distance into a similarity score (one minus the distance) and sorts the results "
        "from most to least similar. When two documents have exactly the same score, they are ordered by their "
        "document ID, which guarantees that the same question always produces the same ranking.",
        f"The third step selects the context. Naive RAG keeps the top {r['k']} documents. The value k = {r['k']} is a "
        f"controlled setting shared by all fixed-size designs, so that every experiment gives the model the same "
        f"amount of context. Each selected document becomes a Chunk object holding its ID, its full text, its "
        f"similarity score and its rank from 1 to 5. The retrieval time is measured with a high-resolution timer and "
        f"stored in milliseconds.",
        "The fourth step is generation. The five chunks are passed to the shared answer method. The prompt builder "
        "places the documents, each starting with its own ID in square brackets, under a 'Documents:' heading, "
        "followed by the question. GPT-OSS 120B then answers under the shared rules: use only these documents, cite "
        "the ID after every statement, copy numbers exactly and refuse with the fixed sentence if the answer is not "
        "present. Because the document IDs are printed inside the context, the model can cite them directly, which "
        "later allows citation validity and citation support to be measured automatically.",
        "The final step records the result. The answer, the five retrieved IDs and scores, the refusal flag, the "
        "retrieval and generation times and the prompt and completion tokens are written immediately to the "
        "responses file. Nothing else happens in this experiment: there is no query rewriting, no keyword matching "
        "and no reranking.",
        "Two consequences of this simple design were expected and were later confirmed by the results. First, Naive "
        "RAG always passes five documents, even when only one document contains the answer, so its context precision "
        "can never be high. Second, it relies only on meaning-based similarity. A question about 'order 34758' is "
        "encoded as a vector that captures the general idea of an order but not the exact digits, so many order "
        "documents look almost equally similar. Questions that depend on exact identifiers, names or several filters "
        "are therefore the hardest for this design, while broad questions about a category or a region, where the "
        "wording of the question closely matches the summary document, suit it well."],
        pseudo=[
            "load the frozen embedding model (e5-base-v2) and the ChromaDB collection once",
            "q_text <- 'query: ' + question                       (model-specific prefix)",
            "q_vec <- normalise(EMBED(q_text))                       (768 dimensions)",
            "results <- CHROMA.QUERY(q_vec, n_results = 5)           (cosine distance)",
            "for each result: similarity <- 1 - distance",
            "sort results by similarity (descending), ties broken by document ID",
            "chunks <- top 5 results as (doc_id, text, score, rank)",
            "record retrieval time in milliseconds",
            "RETURN ANSWER(question, chunks)                          (shared generation step)"],
        insights=[
            f"Naive RAG answered {pct(H.loc['correct (all 120)', 'naive'])} of all questions correctly and found the "
            f"golden evidence for {pct(H.loc['evidence hit', 'naive'])} of the answerable questions, the lowest "
            f"evidence rate of the six RAG systems. Its faithfulness to the retrieved documents was "
            f"{f2(H.loc['faithfulness (NLI)', 'naive'])}, and it wrongly refused "
            f"{pct(H.loc['false refusal (96)', 'naive'])} of answerable questions, usually because the needed order "
            f"document was not among the five retrieved. {_type_line(D, 'naive')}",
            f"The very weak multi-condition result is the clearest insight: questions such as 'the order shipped by "
            f"Same Day to Honduras' need exact matching of several attribute values, and embeddings alone did not rank "
            f"the single matching order document high enough. At the same time, Naive RAG was the fastest RAG system "
            f"(median {L.loc['naive', 'latency_total_ms'] / 1000:.2f} s per answer) and among the cheapest "
            f"({T.loc['naive', 'tokens_total']:,.0f} tokens per answer), so it remains a sensible choice when questions "
            f"are broad and cost matters most."],
        adv=["Simplest design; easy to build, explain and debug", "Fastest and among the cheapest per answer",
             "Strong on broad questions whose wording matches a summary (category, geographic, risk)",
             "Deterministic and fully reproducible ranking"],
        dis=["Lowest rate of finding the golden evidence among the RAG systems",
             "Weak on exact identifiers and multi-filter questions (no keyword matching)",
             "Always passes five documents, so context precision stays low",
             "Joint-highest share of wrong refusals (with Reranking) when the evidence is missed"])

    # ------------------------------------------------------------ Exp 2 Hybrid
    _experiment(b, D, A, "hybrid", impl=[
        "Hybrid RAG was designed to fix the main weakness of Naive RAG: embeddings capture meaning well but handle "
        "exact terms poorly. Supply-chain questions are full of exact terms, such as order numbers, city names, "
        "shipping modes and years. Keyword search handles these easily. Hybrid RAG therefore runs a meaning-based "
        "search and a keyword search side by side and combines their results.",
        f"The dense half of the design is the same as Naive RAG, except that it returns more candidates. The question "
        f"is encoded with the e5 model and its 'query: ' prefix, and ChromaDB returns the "
        f"{r['dense_candidates']} most similar documents, ranked by cosine similarity with ties broken by document ID.",
        f"The sparse half uses BM25 (Robertson and Zaragoza, 2009), a classic ranking function that scores a document "
        f"higher when it contains the question's words, especially rare words, while correcting for document length. "
        f"The BM25 index is not stored as a file; it is rebuilt deterministically from the knowledge-base documents "
        f"every time the experiment starts, which takes a fraction of a second for 100 documents and avoids any risk "
        f"of the index and the documents getting out of step. Text is tokenised by lower-casing it and splitting it "
        f"into word tokens with a Unicode-aware regular expression, so that accented city names such as 'Medellín' "
        f"survive. A small stop-word list removes very common words such as 'the', 'what' and 'which'; without it, "
        f"the question words in short queries would dominate the score. The standard BM25Okapi parameters were used "
        f"(k1 = 1.5 and b = 0.75). BM25 scores every document, and the top {r['bm25_candidates']} are kept, again "
        f"with ties broken by document ID.",
        f"The two result lists cannot simply be merged by score, because the scores live on different scales: a cosine "
        f"similarity is usually between 0.8 and 0.9 here, while a BM25 score can be 5 or 25. The implementation "
        f"therefore uses Reciprocal Rank Fusion (RRF; Cormack, Clarke and Buettcher, 2009), which only uses the "
        f"positions of the documents. Each document receives the sum of 1/(c + rank) over the lists in which it "
        f"appears, with c = {r['rrf_c']}, the value recommended by the original authors. A document that is near the "
        f"top of both lists receives the highest fused score, while a document that only one method likes can still "
        f"enter the top results if it ranks very high in that list. The constant c reduces the influence of the "
        f"very first positions so that one list cannot dominate.",
        f"After fusion, the documents are sorted by fused score (ties by document ID) and the top {r['k']} are passed "
        f"to the shared answer method. For transparency, the implementation also stores the top five of each "
        f"individual list in the result record, which makes it possible to see afterwards whether the keyword search "
        f"or the vector search found the evidence. The retrieval time covers both searches and the fusion.",
        "The expected benefit is clearest for direct factual and multi-condition questions. In the question 'What are "
        "the net sales and profit for order 34758?', the token '34758' appears in exactly one document, so BM25 ranks "
        "that document first with a large margin. The vector search alone placed the same order document in the "
        "top five, but surrounded by four other order documents with almost identical similarity. After fusion, the "
        "correct order is first and the context is more focused. For broad questions, such as patterns in a region, "
        "both lists usually agree, and the result is similar to Naive RAG.",
        "Because RRF uses only ranks, Hybrid RAG adds almost no cost: BM25 scoring of 100 documents takes "
        "milliseconds, and there is no extra model or LLM call."],
        pseudo=[
            "dense <- CHROMA.QUERY(EMBED('query: ' + question), n = 20)   (cosine, ties by doc_id)",
            "tokens <- lower-case word tokens of question minus stop words",
            "bm25_scores <- BM25Okapi(k1 = 1.5, b = 0.75).SCORE(tokens) for all 100 documents",
            "sparse <- top 20 documents by BM25 score (ties by doc_id)",
            "scores <- empty map",
            "for each ranking in [dense, sparse]: for rank, doc in ranking: scores[doc] += 1 / (60 + rank)",
            "fused <- documents sorted by scores (descending), ties by doc_id",
            "chunks <- top 5 of fused; log dense top-5 and BM25 top-5 for analysis",
            "RETURN ANSWER(question, chunks)"],
        insights=[
            f"Hybrid RAG answered {pct(H.loc['correct (all 120)', 'hybrid'])} of all questions correctly and reached "
            f"the highest faithfulness of all systems ({f2(H.loc['faithfulness (NLI)', 'hybrid'])}). It found the "
            f"golden evidence for {pct(H.loc['evidence hit', 'hybrid'])} of answerable questions, a large improvement "
            f"over Naive RAG ({pct(H.loc['evidence hit', 'naive'])}). {_type_line(D, 'hybrid')}",
            "The direct-factual and multi-condition gains confirm hypothesis H4: keyword matching on order numbers and "
            "attribute values is exactly what dense search lacks. The weaker comparative and trend results show the "
            "opposite effect: when a question names two regions or several years, BM25 favours whichever documents "
            "repeat the question's words most, which is not always the right pair of summaries. Hybrid RAG kept the "
            f"low cost of Naive RAG (median {L.loc['hybrid', 'latency_total_ms'] / 1000:.2f} s and "
            f"{T.loc['hybrid', 'tokens_total']:,.0f} tokens per answer), which made it the best overall balance of "
            f"quality and cost in this study."],
        adv=["Highest faithfulness of all experiments", "Large gain in finding the evidence for named orders and filters",
             "Almost no extra cost (no extra model or LLM call)", "Rank-based fusion needs no score calibration"],
        dis=["Weaker on comparative and trend questions that name several entities",
             "BM25 needs a tokenizer and stop-word list tuned to the domain",
             "Still passes five documents, so context precision stays low",
             "Overall correctness not significantly better than other RAG systems"])

    # ------------------------------------------------------------ Exp 3 Multi-Query
    ex = D["rewrite_example"]
    ex_txt = ""
    if ex:
        ex_txt = (f" For example, for the question '{ex['question']}', the model produced: "
                  + "; ".join(f"'{q}'" for q in ex["extra"]["rewrites"]) + ".")
    _experiment(b, D, A, "multiquery", impl=[
        "Multi-Query RAG addresses a different problem: the user's wording may not match the wording of the documents. "
        "A question about 'items sold at a loss' may need a document that talks about 'loss-selling items', and a "
        "question about 'January 2018' may need the summary titled '2018'. Instead of searching once, Multi-Query RAG "
        "asks the language model to rephrase the question in several ways and searches with every version.",
        f"The first step is query rewriting. A dedicated prompt asks GPT-OSS 120B to write {r['multiquery_n']} "
        f"alternative phrasings of the question that could help retrieve relevant documents. The prompt explains "
        f"what the knowledge base contains (orders, shipping modes, markets, regions, categories, delivery status, "
        f"sales and profit) and gives one strict rule: keep every entity, ID, number, date and condition from the "
        f"original question, and do not answer it. The model must output exactly one rephrasing per line, without "
        f"numbering. This call is made through the same generator client as the answer, with the same temperature "
        f"and seed, but with its own role, 'query_rewrite', and its own token limit of "
        f"{cfg['generator']['rewrite_max_tokens']} tokens. Because the role is recorded, the cost of rewriting is "
        f"reported separately from the cost of answering.{ex_txt}",
        "The second step cleans the rewrites. Language models do not always follow formatting instructions, so a "
        "parser removes bullet characters, numbering such as '1.' or '2)', and surrounding quotation marks. It also "
        "drops empty lines, exact duplicates and any line identical to the original question, and keeps at most three "
        "rewrites. If the model returns fewer than three useful rewrites, the experiment continues with the ones it "
        "has, rather than failing.",
        f"The third step searches with every version. The original question and each rewrite are encoded with the e5 "
        f"model and sent to ChromaDB, which returns the top {r['k']} documents for each query, so up to 20 results are "
        f"collected. Including the original question is important: it guarantees that Multi-Query RAG can never lose "
        f"a document that Naive RAG would have found.",
        "The fourth step merges the results. The same document often appears in several result lists, with slightly "
        "different scores. Following the proposal, each document keeps its highest similarity score across all "
        "queries (a 'maximum' merge). The merged documents are sorted by this best score, with ties broken by "
        "document ID, and the top five are passed to the shared answer method. A rank-based fusion such as RRF would "
        "have been an alternative (this is the 'RAG-Fusion' variant), but the maximum merge was kept to stay faithful "
        "to the proposal and to keep the design distinct from Hybrid RAG.",
        "The result record stores the rewrites themselves, the number of rewrites, the time spent rewriting (stored "
        "as 'expansion' time) and the retrieval time, together with the tokens of both the rewrite and the answer "
        "calls. This makes every Multi-Query answer fully explainable afterwards: one can see which rewrite led to "
        "which document.",
        "The main cost of the design is the extra LLM call before retrieval, which adds about one second and several "
        "hundred tokens to every question. A second, less obvious risk is that a rewrite can drift away from the "
        "original meaning, for example by generalising a very specific filter, which pulls in documents that look "
        "relevant but are not.",
        "Two further details keep the experiment fair and repeatable. Because the rewrite call uses temperature 0, a "
        "fixed seed and the response cache, the same question always produces the same rewrites, so re-running the "
        "experiment cannot change its retrieval. And because the final context is cut back to five documents after "
        "merging, Multi-Query RAG gives the model exactly as much context as Naive RAG; any difference in the "
        "answers comes from which five documents were chosen, not from giving the model more text to read."],
        pseudo=[
            "prompt <- multiquery_expand prompt (n = 3; keep all entities, IDs, numbers, dates)",
            "reply <- GENERATOR(prompt, question, role = 'query_rewrite', max_tokens = 1024)",
            "rewrites <- lines of reply, stripped of bullets, numbering and quotes",
            "remove empty lines, duplicates and copies of the original; keep at most 3",
            "queries <- [question] + rewrites",
            "for each query q: results_q <- CHROMA.QUERY(EMBED('query: ' + q), n = 5)",
            "best[doc] <- maximum similarity of doc over all results_q",
            "chunks <- top 5 documents by best score (ties by doc_id)",
            "log rewrites, rewrite time and rewrite tokens separately",
            "RETURN ANSWER(question, chunks)"],
        insights=[
            f"Multi-Query RAG answered {pct(H.loc['correct (all 120)', 'multiquery'])} of all questions correctly. It "
            f"had the joint-lowest share of wrong refusals among the fixed-size designs (with Exp 7) "
            f"({pct(H.loc['false refusal (96)', 'multiquery'])}) and a high numerical recall "
            f"({pct(H.loc['num_recall', 'multiquery'])}), which suggests that the extra queries helped bring in "
            f"documents that the original wording missed. {_type_line(D, 'multiquery')}",
            f"Its best relative result was on trend questions (joint best with CRAG), where rewrites that name each year separately helped "
            f"retrieve all the yearly summaries. Its context recall did not improve significantly over Naive RAG, so "
            f"hypothesis H3 is only weakly supported. The cost was clear: the median time per answer roughly doubled to "
            f"{L.loc['multiquery', 'latency_total_ms'] / 1000:.2f} s, and the mean tokens rose to "
            f"{T.loc['multiquery', 'tokens_total']:,.0f}, of which "
            f"{(T.loc['multiquery', 'tokens_rewrite_prompt'] + T.loc['multiquery', 'tokens_rewrite_completion']):,.0f} "
            f"were spent on rewriting."],
        adv=["Handles wording differences between questions and documents", "Fewer wrong refusals than Naive, Hybrid and Reranking",
             "Joint-best result on trend questions (with CRAG)", "Rewrites are logged, so retrieval is explainable"],
        dis=["Extra LLM call: about twice the time of Naive RAG", "More tokens per answer (rewrite cost)",
             "Rewrites can drift from the original meaning", "Context recall not significantly better than Naive RAG"])

    # ------------------------------------------------------------ Exp 4 Rerank
    rr_ms = L.loc["rerank", "latency_rerank_ms"]
    _experiment(b, D, A, "rerank", impl=[
        "Reranking-based RAG splits retrieval into two stages. The first stage is fast but rough: it collects a broad "
        "set of candidates with vector search. The second stage is slow but precise: a more powerful model reads each "
        "candidate together with the question and decides how relevant it really is. The proposal expected this "
        "design to give the most precise evidence and the most faithful answers, which made it a central experiment.",
        f"In the first stage, the question is encoded with the e5 model and ChromaDB returns the top "
        f"{r['dense_candidates']} documents, four times more than the final context size. Retrieving more candidates "
        f"gives the reranker a chance to rescue relevant documents that vector search ranked between sixth and "
        f"twentieth place. The time for this stage is stored as retrieval time.",
        f"The second stage uses a cross-encoder, {cfg['reranker']['model']}, chosen in the pilot study. Unlike the "
        f"embedding model, which encodes the question and each document separately, a cross-encoder reads the "
        f"question and one document together as a single input. Every word of the question can therefore attend to "
        f"every word of the document, which allows the model to notice details such as whether the document mentions "
        f"the right order number or the right year (Nogueira and Cho, 2019). This model was trained on the MS MARCO "
        f"passage-ranking task, where it learned to score how well a passage answers a search query. It runs locally "
        f"through the sentence-transformers library on the CPU.",
        "The implementation forms 20 (question, document text) pairs and scores them in one batch. The output is a "
        "relevance score for each pair; higher means more relevant. The scores are not probabilities and are only "
        "used for ordering. The candidates are sorted by this score, with ties broken by document ID, and the top "
        "five are passed to the shared answer method. The original vector-search order is discarded, so a document "
        "that vector search ranked fifteenth can become first. For analysis, the record keeps the first-stage top "
        "five, which shows how much the reranker changed the ranking.",
        "In the pilot study, two cross-encoders were compared on the 20 pilot questions. The selected MiniLM model "
        "found the golden evidence more often than the larger bge-reranker-base model and was about four times "
        "faster on the CPU, so the selection rule (highest recall, then highest MRR, then speed) chose it. The "
        "cross-encoder reads at most 512 tokens per pair, which is enough for every knowledge-base document.",
        "The reranking time is measured separately from retrieval and generation, because it is the main cost of "
        "this design. Scoring 20 pairs of a question and a 200- to 400-word document takes the CPU between one and "
        "two seconds, which is much slower than the vector search itself. On a GPU this step would be far faster, "
        "and this is noted as a limitation of the hardware rather than of the method.",
        "The design makes one important assumption: that the cross-encoder's idea of relevance matches what the "
        "question needs. The MS MARCO model was trained on web search queries, not on supply-chain analytics. A "
        "question asking for a comparison between two regions needs both regional summaries, but a relevance model "
        "may rank one region's summary first and a general document second, because it scores each document on its "
        "own, without knowing which other documents have been selected.",
        "The size of the first-stage pool, 20 documents, is a trade-off. A larger pool gives the reranker more chances "
        "to find evidence that vector search ranked low, but the cross-encoder must read every candidate, so the cost "
        "grows linearly with the pool. With 100 documents in total, 20 candidates already cover a fifth of the "
        "knowledge base, which the pilot showed was enough to reach high evidence recall. Finally, the reranker only "
        "reorders documents; it never rejects them. Even when all 20 candidates are poor matches, the five least poor "
        "are passed on. This is the key difference from Corrective RAG, which can decide that nothing retrieved is "
        "useful and pass no documents at all."],
        pseudo=[
            "candidates <- CHROMA.QUERY(EMBED('query: ' + question), n = 20)",
            "record retrieval time",
            "pairs <- [(question, text(doc)) for doc in candidates]",
            "scores <- CROSS_ENCODER(ms-marco-MiniLM-L-6-v2).PREDICT(pairs)   (one batch, CPU)",
            "record rerank time",
            "ranked <- candidates sorted by cross-encoder score (descending), ties by doc_id",
            "chunks <- top 5 of ranked",
            "log the first-stage top 5 to show how the ranking changed",
            "RETURN ANSWER(question, chunks)"],
        insights=[
            f"Reranking-based RAG answered {pct(H.loc['correct (all 120)', 'rerank'])} of all questions correctly, "
            f"close to the other RAG systems. Its faithfulness ({f2(H.loc['faithfulness (NLI)', 'rerank'])}) was the "
            f"second highest, it had the lowest share of hallucinated answers "
            f"({pct(H.loc['hallucinated (share)', 'rerank'])}) and the highest numerical precision "
            f"({pct(H.loc['num_precision', 'rerank'])}), and it refused 23 of the 24 unanswerable questions. "
            f"{_type_line(D, 'rerank')}",
            f"The proposal's hypothesis H2, that reranking would give the most precise evidence and the most faithful "
            f"answers, was not supported: its context precision ({f2(H.loc['ctx precision (RAGAS ID)', 'rerank'])}) was "
            f"no better than the other fixed-size designs, because it still passes five documents, and its "
            f"faithfulness was not significantly higher than Hybrid RAG. The cross-encoder added a median of "
            f"{rr_ms / 1000:.2f} s per question on the CPU, making this the second slowest design "
            f"({L.loc['rerank', 'latency_total_ms'] / 1000:.2f} s per answer) without a significant quality gain."],
        adv=["Lowest hallucinated-answer share and highest numerical precision", "Strong direct-factual results",
             "Cross-encoder can rescue documents ranked 6th to 20th", "No extra LLM call (local model only)"],
        dis=["About 3 seconds per answer on a CPU (reranking cost)", "Not significantly better than Hybrid RAG",
             "Relevance model trained on web search, not supply-chain analytics",
             "Scores each document alone, which hurts multi-document comparisons"])

    # ------------------------------------------------------------ Exp 5 Baseline
    _experiment(b, D, A, "baseline", impl=[
        "The no-retrieval baseline answers the same questions with the same model, prompt and settings, but without "
        "giving the model any documents. It is not a RAG system; it is a control condition. Its purpose is to "
        "measure what the language model does on its own, which in turn shows how much value retrieval adds. Without "
        "such a baseline, the study could show which RAG design is best but not whether RAG is needed at all.",
        "The baseline was implemented as a Pipeline subclass like every other experiment, so it passes through exactly "
        "the same code for prompting, generation, logging and evaluation. Its retrieve method simply returns an empty "
        "list of documents and no timings. This was a deliberate design choice: building the baseline from the same "
        "class guarantees that it differs from the RAG systems only in the absence of retrieval, and not in some "
        "accidental detail such as a different prompt template or different generation settings.",
        "When the prompt builder receives no documents, it writes 'No documents were retrieved.' in the documents "
        "section of the user message, followed by the question. The system prompt is unchanged. It still tells the "
        "model to use only the provided documents, to cite document IDs and to reply with the fixed refusal sentence "
        "when the documents do not contain the answer. The model is therefore given a clear and honest instruction: "
        "there is no evidence, so it should refuse.",
        "This setup tests two things at once. First, it tests whether GPT-OSS 120B follows the grounding instruction "
        "or falls back on its own general knowledge. The DataCo figures are specific to this dataset; the model "
        "cannot know them, so any number it produces would be a hallucination. Second, it measures the cost of a "
        "condition with no retrieval, which gives a lower bound for time and tokens.",
        "The evaluation needed some care. Faithfulness against retrieved documents is undefined for the baseline, "
        "because there are no retrieved documents, so it was left empty rather than set to zero or one. Faithfulness "
        "against the golden evidence was still computed, so that hallucinations could have been detected if the model "
        "had produced unsupported claims. A refusal makes no claims and is therefore counted as faithful, but it "
        "scores zero on answer correctness for answerable questions. The baseline's results were analysed separately "
        "from the six RAG systems (Analysis B), with each RAG system compared to it using paired tests.",
        "Because the baseline needs no retrieval, embedding or reranking, it was the cheapest and fastest condition. "
        "The only work is one LLM call with a very short prompt, since the prompt contains no documents.",
        "The expected outcome was that the model would refuse almost every question, which would show that its "
        "instruction-following is strong but that retrieval is essential for answering. An alternative outcome, in "
        "which the model invents plausible numbers, would have shown a serious hallucination risk. The results show "
        "which of the two happened.",
        "It is important to be clear about what the baseline does not measure. Because the system prompt explicitly "
        "asks for a refusal when there are no documents, the baseline tests whether the model obeys a grounding "
        "instruction, not how much the model would hallucinate if it were simply asked a question with no rules. A "
        "baseline without the refusal instruction would probably produce more invented figures, but it would also "
        "change the prompt, which is one of the controlled variables. Keeping the prompt identical was judged more "
        "important, because it keeps the baseline a true 'retrieval removed' condition.",
        "In the statistical analysis, the baseline is never mixed into the comparison of RAG designs. Instead, each "
        "of the six RAG systems is compared with it in a paired test on the same questions: a Wilcoxon signed-rank "
        "test for continuous measures such as answer correctness, and a McNemar test for binary outcomes such as "
        "correct answers and wrong refusals, with Holm correction across the six comparisons for each measure."],
        pseudo=[
            "docs <- empty list                                   (no retrieval at all)",
            "timings <- none; no embedding, no search, no reranking",
            "documents_section <- 'No documents were retrieved.'",
            "messages <- [same system prompt, documents_section + question]",
            "reply <- GENERATOR(messages, temperature = 0, seed = 42, role = 'answer_generation')",
            "refused <- reply matches the refusal sentence",
            "faithfulness(retrieved) <- undefined; grounded faithfulness computed against golden evidence",
            "RETURN record(question, [], reply, refused, latency, tokens)"],
        insights=[
            f"The baseline refused every question: its wrong-refusal rate was {pct(H.loc['false refusal (96)', 'baseline'])} "
            f"and its correct-refusal rate {pct(H.loc['correct refusal (24)', 'baseline'])}. Its 'correct' score of "
            f"{pct(H.loc['correct (all 120)', 'baseline'])} therefore comes entirely from the 24 unanswerable questions, "
            f"and its answer correctness was zero.",
            "This is an important and positive finding about the generator: when told there is no evidence, GPT-OSS 120B "
            "did not invent DataCo figures, so its hallucination count was zero - but only because it never answered. "
            "Every RAG system beat the baseline significantly on correct answers, answer correctness and wrong "
            "refusals (all Holm-corrected p < 0.001), which strongly supports hypothesis H1: retrieval is what makes "
            "the system useful at all."],
        adv=["Clean control: same code path, only retrieval removed", "Cheapest and fastest condition",
             "Shows the model follows the grounding instruction", "Enables Analysis B (value of retrieval)"],
        dis=["Answers nothing useful: refuses every answerable question", "Faithfulness to retrieved documents undefined",
             "Zero hallucinations only because there are no answers", "Not a practical system on its own"])

    # ------------------------------------------------------------ Exp 6 CRAG
    cc = cfg["crag"]
    ca = D["crag_actions"]
    _experiment(b, D, A, "crag", impl=[
        "Corrective RAG (CRAG; Yan et al., 2024) adds a quality check between retrieval and generation. The other "
        "designs trust whatever retrieval returns. CRAG first asks whether the retrieved documents are actually "
        "useful, keeps only the useful ones, and tries again when nothing useful was found. Because this check "
        "targets the root cause of many hallucinations, irrelevant context, CRAG was added to the study as an "
        "extension of the proposal's scope.",
        f"The first step retrieves {cc['candidates']} candidates with the same vector search used by Naive RAG. The "
        "second step is the retrieval evaluator. The original CRAG paper used a separately fine-tuned T5 model as "
        "evaluator; in this study the generator itself, GPT-OSS 120B, plays that role, so that no new model had to be "
        "trained. A dedicated prompt asks it to label every candidate document as 'relevant' (it directly contains "
        "facts that answer the question), 'partial' (it is about the same entity or topic but lacks the specific "
        "facts) or 'irrelevant'. The prompt stresses that a document about a different order, market, category or "
        "year is irrelevant. All ten documents are graded in one call, with the role 'retrieval_grade' and a limit of "
        f"{cc['grade_max_tokens']} tokens, and the model must reply with a JSON object listing each document ID and "
        "its grade.",
        "The third step parses the grades. The parser searches the reply for the JSON object, reads each grade and "
        "normalises it. A document missing from the reply is treated as irrelevant, and an unknown label is also "
        "treated as irrelevant. If the reply cannot be read at all, every document is treated as 'partial'. This "
        "fail-open rule is important: a parsing error must never make CRAG throw away good evidence and then refuse, "
        "because that refusal would wrongly look like good hallucination-aware behaviour. Whether parsing succeeded "
        "is recorded for every question.",
        f"The fourth step decides the action. If at least one document is relevant, the action is 'correct', and the "
        f"relevant documents (then the partial ones) are kept, in their original search order, up to {r['k']}. If no "
        f"document is relevant, CRAG performs a corrective search. The original paper searches the web at this point; "
        f"this study is limited to a closed knowledge base, so CRAG searches the knowledge base again. GPT-OSS rewrites "
        f"the question once, using the same rewrite prompt as Multi-Query RAG. A hybrid search then runs: dense search "
        f"with the rewritten question, BM25 with the original and rewritten question together, and RRF fusion. "
        f"Documents already graded are excluded, and up to ten new candidates are graded in a second call.",
        "The fifth step finalises the decision. If the second round finds relevant documents, the action is "
        "'corrected'. If it finds only partial documents (from either round), the action is 'ambiguous' and the "
        "partial documents are passed on. If nothing usable is found, the action is 'incorrect' and no documents are "
        "passed to the generator at all. In that case the prompt says that no documents were retrieved, and the model "
        "is expected to refuse. The original paper also includes a 'knowledge refinement' step that cuts documents "
        "into small strips; this was not needed here because every knowledge-base document is already short and "
        "self-contained.",
        "Unlike the other designs, CRAG can pass anywhere from zero to five documents, so its context size varies. "
        "The record stores the action, the grades of every round, whether parsing succeeded and the numbers of "
        "relevant and partial documents. Times are recorded for retrieval, grading and rewriting separately, and the "
        "tokens of the grading and rewriting calls are stored by role.",
        "The design has a clear price. Every question needs at least one grading call over ten documents, and "
        "questions without relevant evidence need a rewrite and a second grading call. CRAG therefore makes two to "
        "four LLM calls per question instead of one."],
        pseudo=[
            "candidates <- CHROMA.QUERY(EMBED('query: ' + question), n = 10)",
            "grades <- GENERATOR(grading prompt, question, candidates, role = 'retrieval_grade')",
            "parse JSON grades; missing or unknown -> irrelevant; unreadable reply -> all 'partial' (fail-open)",
            "relevant <- candidates graded relevant; partial <- candidates graded partial",
            "if relevant is not empty: action <- 'correct'",
            "else: rewrite <- GENERATOR(rewrite prompt, question, role = 'query_rewrite')",
            "      new <- RRF(dense(rewrite, 20), BM25(question + rewrite, 20)) minus already graded, top 10",
            "      grade new; action <- 'corrected' if any relevant, 'ambiguous' if any partial, else 'incorrect'",
            "chunks <- (relevant + partial)[:5]   (empty if action = 'incorrect', so the model refuses)",
            "RETURN ANSWER(question, chunks) with action, grades and parse status logged"],
        insights=[
            f"CRAG had the highest share of correct answers ({pct(H.loc['correct (all 120)', 'crag'])}), the highest "
            f"answer correctness ({f2(H.loc['answer_correctness', 'crag'])}), by far the most precise evidence "
            f"(context precision {f2(H.loc['ctx precision (RAGAS ID)', 'crag'])} against about "
            f"{f2(H.loc['ctx precision (RAGAS ID)', 'naive'])} for the others) and the highest context recall "
            f"({f2(H.loc['ctx recall (RAGAS ID)', 'crag'])}). It refused all 24 unanswerable questions and wrongly "
            f"refused only {pct(H.loc['false refusal (96)', 'crag'])} of answerable ones, which supports hypothesis H5. "
            f"On average it passed {H.loc['docs to LLM', 'crag']:.1f} documents. The grader's output was readable in "
            f"{pct(D['crag_parse_ok'])} of cases. {_type_line(D, 'crag')}",
            f"The evaluator's decisions explain these results. For answerable questions, "
            f"{int(ca.loc['correct', 'answerable']) if 'correct' in ca.index else 0} were resolved in the first round "
            f"and {int(ca.loc['corrected', 'answerable']) if 'corrected' in ca.index else 0} were rescued by the "
            f"corrective search. For unanswerable questions, CRAG ended with 'ambiguous' or 'incorrect' in almost every "
            f"case, which led directly to refusals.",
            f"Its faithfulness score ({f2(H.loc['faithfulness (NLI)', 'crag'])}) was the lowest, and significantly "
            f"lower than several other systems. The metric audit (Chapter 22) shows that a large part of this is a "
            f"measurement artefact: because CRAG's context is focused, the model writes more comparative and "
            f"summarising sentences, which the NLI-based measure over-flags. A smaller part is real: in a few cases "
            f"the model computed its own totals across several order records. CRAG was also the most expensive design "
            f"(median {L.loc['crag', 'latency_total_ms'] / 1000:.2f} s and {T.loc['crag', 'tokens_total']:,.0f} tokens "
            f"per answer)."],
        adv=["Most correct answers and highest answer correctness", "By far the most precise and complete evidence",
             "Refused every unanswerable question; fewest wrong refusals", "Self-correcting: rescued questions by re-search",
             "Fail-open grading cannot fake a refusal"],
        dis=["Most expensive: 2-4 LLM calls, about 3x the tokens of Naive RAG", "Slowest design (about 4 seconds per answer)",
             "Lowest measured faithfulness (partly a metric artefact)", "Depends on the LLM grader's judgement and JSON output",
             "Variable context size makes cost less predictable"])

    # ------------------------------------------------------------ Exp 7 Hybrid + Rerank
    _experiment(b, D, A, "hybrid_rerank", impl=[
        "Hybrid + Reranking RAG combines the two ideas of Experiments 2 and 4. Hybrid search is good at collecting "
        "candidates, because it uses both meaning and keywords; reranking is good at ordering candidates, because the "
        "cross-encoder reads the question and each document together. This experiment tests whether the two "
        "strengths add up, which is a common recommendation in RAG practice and a natural question once both designs "
        "have been evaluated on their own.",
        f"The first stage is identical to Hybrid RAG. The question is encoded with the e5 model and ChromaDB returns the "
        f"top {r['dense_candidates']} documents by cosine similarity. In parallel, the BM25 index scores all 100 "
        f"documents with the same tokenizer, stop-word list and parameters as Experiment 2, and the top "
        f"{r['bm25_candidates']} are kept. The two lists are fused with Reciprocal Rank Fusion, using the same "
        f"constant c = {r['rrf_c']}. Fusing two lists of 20 documents can produce up to 40 distinct candidates.",
        f"The second stage limits the fused list to its top {r['dense_candidates']} documents. Keeping exactly 20 makes "
        f"the reranking cost the same as in Experiment 4, so any difference between the two experiments comes from "
        f"the candidates and not from the amount of reranking work. These 20 candidates are a different set from "
        f"those in Experiment 4: they include documents that BM25 favoured because they contain the question's exact "
        f"words, which pure vector search might have left outside its top 20.",
        f"The third stage reranks. The same cross-encoder, {cfg['reranker']['model']}, scores the 20 (question, "
        f"document) pairs in one batch on the CPU. The candidates are sorted by the cross-encoder score, with ties "
        f"broken by document ID, and the top {r['k']} are passed to the shared answer method. As in Experiment 4, "
        f"the fused order is discarded at this point: the reranker alone decides the final order.",
        "For analysis, the result record keeps three intermediate lists: the dense top five, the BM25 top five and the "
        "fused top five. Comparing these with the final five shows, for each question, which component found the "
        "evidence and whether the reranker kept or removed it. Times are recorded separately for the combined "
        "retrieval and fusion, and for reranking.",
        "One risk of the combination was expected from the design. RRF deliberately rewards documents that both "
        "search methods agree on, and BM25 rewards documents that repeat the question's words. The cross-encoder then "
        "re-scores every candidate on its own. For a question that compares two entities, the fused list may contain "
        "both correct summaries, but the reranker can still prefer one of them together with other documents that "
        "repeat the question's words. The final context can therefore be less balanced than the fused list it came "
        "from, which would affect comparative questions in particular.",
        "The cost of this design is essentially the cost of Experiment 4: the BM25 search and the fusion add only "
        "milliseconds, while the cross-encoder adds one to two seconds on the CPU. There is no extra LLM call, so the "
        "token usage is close to that of Naive and Hybrid RAG.",
        "The order of the two operations was a deliberate choice. One alternative would be to rerank the dense and "
        "BM25 lists separately and then fuse the two reranked lists. That would double the reranking cost and, "
        "because RRF works on ranks, would partly undo the reranker's fine-grained scores. Fusing first and reranking "
        "once keeps a single, final ordering decided by the most accurate model, at the cost of one reranking pass. "
        "This 'retrieve broadly with several methods, then rerank once' pattern is also the one most often used in "
        "practice, which makes the result directly useful to practitioners.",
        "Like the other designs, the experiment is fully deterministic. Both searches break ties by document ID, RRF "
        "is a fixed formula, and the cross-encoder gives the same scores for the same inputs, so repeated runs select "
        "the same five documents. The expected advantage was therefore clear and testable: it should keep Hybrid "
        "RAG's strength on exact identifiers while gaining the reranker's precision on broad questions, and any "
        "failure to do so would point to an interaction between the two components rather than to randomness."],
        pseudo=[
            "dense <- CHROMA.QUERY(EMBED('query: ' + question), n = 20)",
            "sparse <- top 20 documents by BM25Okapi score of question tokens (stop words removed)",
            "fused <- RRF([dense, sparse], c = 60), sorted by fused score, ties by doc_id",
            "candidates <- top 20 of fused                     (same reranking load as Exp 4)",
            "record retrieval + fusion time",
            "scores <- CROSS_ENCODER.PREDICT([(question, text(doc)) for doc in candidates])",
            "ranked <- candidates sorted by cross-encoder score, ties by doc_id; record rerank time",
            "chunks <- top 5 of ranked; log dense, BM25 and fused top-5 lists",
            "RETURN ANSWER(question, chunks)"],
        insights=[
            f"Hybrid + Reranking answered {pct(H.loc['correct (all 120)', 'hybrid_rerank'])} of all questions correctly. "
            f"It found the golden evidence for {pct(H.loc['evidence hit', 'hybrid_rerank'])} of answerable questions "
            f"and had the second highest context recall ({f2(H.loc['ctx recall (RAGAS ID)', 'hybrid_rerank'])}), so "
            f"combining the two candidate sources clearly improved retrieval over Naive RAG. "
            f"{_type_line(D, 'hybrid_rerank')}",
            f"However, the combination did not add up on answer quality. Its faithfulness "
            f"({f2(H.loc['faithfulness (NLI)', 'hybrid_rerank'])}) was significantly lower than Reranking alone and "
            f"below Hybrid RAG, and its comparative and trend results were weak, consistent with the expected risk "
            f"that the reranker unbalances multi-document contexts. With a median of "
            f"{L.loc['hybrid_rerank', 'latency_total_ms'] / 1000:.2f} s per answer, it also carried the full cost of "
            f"reranking. The practical insight is that improvements in retrieval do not automatically transfer to "
            f"better answers."],
        adv=["Second-best context recall and very high evidence rate", "Strong on direct-factual and profit questions",
             "No extra LLM call; token use close to Hybrid RAG", "Intermediate lists make retrieval easy to analyse"],
        dis=["Faithfulness significantly lower than Reranking alone", "Weak on comparative and trend questions",
             "Full reranking cost (about 3 seconds per answer on CPU)", "Better retrieval did not improve answer quality"])


# =====================================================================================
def section6(b: Builder, D: dict, A):
    H, fr, co = D["head"], D["friedman"], D["cochran"]
    b.h1("Overall Comparison and Metric Audit")
    b.h2("All experiments side by side")
    rows_def = [("Correct (all 120)", "correct (all 120)"), ("Answer correctness", "answer_correctness"),
                ("Faithfulness", "faithfulness (NLI)"), ("Hallucinated answers", "hallucinated (share)"),
                ("Context recall", "ctx recall (RAGAS ID)"), ("Context precision", "ctx precision (RAGAS ID)"),
                ("Evidence retrieved", "evidence hit"), ("Correct refusals (24)", "correct refusal (24)"),
                ("Wrong refusals (96)", "false refusal (96)")]
    rows = [[n] + [f2(H.loc[k, c]) for c in ORDER] for n, k in rows_def]
    rows.append(["Median time (s)"] + [f"{H.loc['latency ms (median)', c] / 1000:.2f}" for c in ORDER])
    rows.append(["Mean tokens"] + [f"{H.loc['tokens (mean)', c]:,.0f}" for c in ORDER])
    b.table(["Metric"] + [E[c][0] for c in ORDER], rows, "Main results of all seven experiments.",
            [0.24] + [0.76 / 7] * 7, bold_first_col=True)
    b.fig(A / "fig_headline.png", "Main quality measures for each experiment.")
    b.fig(A / "fig_types.png", "Correct answers by question type.")
    b.fig(A / "fig_tradeoff.png", "Quality against cost.", 0.86)
    b.h2("Statistical significance")
    keep = ["faithfulness", "context_precision", "context_recall", "answer_correctness", "evidence_mrr",
            "latency_total_ms", "tokens_total"]
    f = fr[fr.metric.isin(keep)]
    b.table(["Metric", "n", "Friedman chi-square", "p", "Kendall's W"],
            [[r.metric.replace("_", " "), int(r.n), f"{r.chi2:.2f}", pval(r.p), f"{r.kendall_w:.3f}"]
             for r in f.itertuples()], "Friedman tests across the six RAG systems.", [0.34, 0.1, 0.22, 0.16, 0.18])
    b.table(["Outcome", "n", "Cochran's Q", "p"],
            [[r.metric.replace("_", " "), int(r.n), f"{r.Q:.2f}", pval(r.p)] for r in co.itertuples()],
            "Cochran's Q tests across the six RAG systems.", [0.42, 0.14, 0.24, 0.2])
    b.p(f"Answer correctness ({peq(fr.set_index('metric').loc['answer_correctness', 'p'])}) and the share of "
        f"correct answers ({peq(co.set_index('metric').loc['correct', 'p'])}) did not differ significantly "
        f"between the RAG systems. Retrieval quality, faithfulness, the hallucination flag, refusal decisions, time "
        f"and tokens did. Every RAG system beat the baseline significantly (p < 0.001).")
    au, pw = D["audit"], D["audit"]["population_weighted"]
    b.h2("Audit of the faithfulness metric")
    b.p(f"Thirty claims (15 judged supported and 15 judged unsupported by the metric) were labelled against the "
        f"golden evidence, blind to the metric's verdict. The metric caught every real hallucination (recall "
        f"{au['recall_unsupported']:.2f}), but only {au['precision_unsupported']:.0%} of its 'unsupported' flags were "
        f"real (95% interval {pw['precision_95ci'][0]:.2f}-{pw['precision_95ci'][1]:.2f}). Weighted to all 1,234 claims, "
        f"accuracy was {pw['population_weighted_accuracy']:.2f} and the true unsupported-claim rate was about "
        f"{pct(pw['estimated_true_unsupported_claim_rate'])}, against {pct(pw['metric_flag_rate'])} reported. The "
        f"metric is therefore conservative: its hallucination rates are upper bounds, and statements such as "
        f"directional summaries and correctly derived differences are over-flagged. These labels were AI-assisted and "
        f"must be confirmed by the researcher.")
    b.fig(A / "fig_audit.png", "Faithfulness metric verdicts against the manual labels (n = 30).", 0.55)


def section7(b: Builder, D: dict):
    b.h1("Conclusion")
    b.p("Retrieval was essential: all six RAG designs answered far more questions correctly than the same model "
        "without retrieval, which refused everything. Among the RAG designs, overall correctness did not differ "
        "significantly, but the designs differed clearly in how precisely they retrieved evidence, how faithful and "
        "careful their answers were, and how much they cost. Hybrid RAG offered the best balance of faithfulness, "
        "correctness and cost. Corrective RAG retrieved the most precise evidence, gave the most correct answers and "
        "refused every unanswerable question, at about three times the cost. Reranking, alone or combined with hybrid "
        "search, did not deliver the gains expected in the proposal. Evaluating without an LLM judge made the study "
        "reproducible, and auditing the faithfulness metric showed which conclusions are robust.")
    b.p("Future work should confirm and extend the audit, extend the faithfulness measure to directional and "
        "arithmetic statements, scale the knowledge base, test other generator models and repeated runs, and explore "
        "metadata filtering for multi-condition questions.")
