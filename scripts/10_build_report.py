"""Builds the single final thesis report (PDF) from the experiment artefacts.

  python scripts/10_build_report.py RUN_ID

Every number, table and chart is read from the result files, so the report can be rebuilt
after any re-run (for example once the audit labels are confirmed).
Output: docs/final_thesis_report.pdf
"""
import ast
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs" / "report"))

from reportlab.platypus import NextPageTemplate, PageBreak, Paragraph, Spacer  # noqa: E402

import content as C  # noqa: E402
import content_final as X  # noqa: E402
import content_v2 as V  # noqa: E402
import data  # noqa: E402
import figures as F  # noqa: E402
from layout import S, Builder, ThesisDoc, esc, toc  # noqa: E402

TITLE = ("RAGAS-Based Statistical Evaluation of Hallucination-Aware Retrieval-Augmented Generative AI for "
         "Explainable Supply Chain Delivery Risk Analysis")


def make_figures(D, A: Path):
    A.mkdir(parents=True, exist_ok=True)
    H = D["head"]
    F.pipeline_diagram(A / "fig_pipeline.png")
    F.evaluation_diagram(A / "fig_eval.png")
    for c in F.ORDER:
        F.architecture_diagram(c, A / f"arch_{c}.png")
    F.headline_panels(H, A / "fig_headline.png")
    F.retrieval_panels(H, A / "fig_retrieval.png")
    F.hallucination_panels(H, A / "fig_halluc.png")
    F.refusal_panels(H, A / "fig_refusal.png")
    F.type_heatmap(D["by_type"], A / "fig_types.png")
    F.tradeoff_scatter(H, A / "fig_tradeoff.png")
    F.pilot_bars(D["pilot"], A / "fig_pilot.png")
    F.confusion_matrix(D["audit"]["confusion"], A / "fig_audit.png")
    F.counts_bar(D["kb"]["doc_type_counts"], "Knowledge-base documents by type (100 in total)", A / "fig_kb.png")
    F.counts_bar(D["eval_types"], "Evaluation questions by type (120 in total)", A / "fig_qtypes.png",
                 color="#eb6834")
    e = D["eda"]
    F.single_bars(e["by_mode"], "Late-delivery rate by shipping mode", A / "eda_mode.png", ylabel="Late items (%)",
                  ref=e["late_rate"], ref_label="all data")
    F.single_bars(e["by_market"], "Late-delivery rate by market", A / "eda_market.png", ylabel="Late items (%)",
                  ref=e["late_rate"], ref_label="all data")
    F.single_bars(e["by_year"], "Late-delivery rate by order year (2018: January only)", A / "eda_year.png",
                  ylabel="Late items (%)", ref=e["late_rate"], ref_label="all data")
    F.crag_actions_chart(D["crag_actions"], A / "fig_crag_actions.png")


def count_tests() -> tuple[int, int]:
    tree = ast.parse((ROOT / "tests/test_faithfulness_validation.py").read_text(encoding="utf-8"))
    cases = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CASES")
    n_cases = len(cases.value.elts)
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider",
                          str(ROOT / "tests")], capture_output=True, text=True, cwd=ROOT)
    m = re.search(r"(\d+) tests? collected", out.stdout)
    return n_cases, int(m.group(1)) if m else 0


def title_page(b: Builder, D):
    b.raw(Spacer(1, 70))
    b.raw(Paragraph(esc(TITLE), S["title"]))
    b.raw(Spacer(1, 26))
    b.raw(Paragraph("MSc Thesis Report", S["center"]))
    b.raw(Paragraph("<i>Final report: implementation, experiments, results and evaluation</i>", S["center"]))
    b.raw(Spacer(1, 60))
    for line in ["<b>Student:</b> Busetty Sahithi (Student ID: PN1229750)", "<b>Thesis Supervisor:</b> Dr Sanjeev Kumar",
                 "Master of Science in Artificial Intelligence and Machine Learning",
                 "Liverpool John Moores University, UK", date.today().strftime("%B %Y")]:
        b.raw(Paragraph(line, S["center"]))
        b.raw(Spacer(1, 4))
    b.raw(Spacer(1, 80))
    b.raw(Paragraph(esc(f"Generated automatically from experiment run {D['run_id']}. Every number, table and figure "
                        f"is read from the result files. This document is a technical reference and draft; the "
                        f"thesis must be written in the student's own words, and AI assistance must be declared as "
                        f"required by university policy."), S["small"]))


def lists_and_abbrev(b: Builder, figs, tabs):
    b.raw(PageBreak())
    b.raw(Paragraph("Contents", S["h1"]))   # plain heading: the contents page does not list itself
    b.raw(toc())
    b.h1("List of Figures", numbered=False)
    for f in figs:
        b.raw(Paragraph(esc(f), S["toc1"]))
    b.h1("List of Tables", numbered=False)
    for t in tabs:
        b.raw(Paragraph(esc(t), S["toc1"]))
    b.h1("Abbreviations", numbered=False)
    b.table(["Abbreviation", "Meaning"], [
        ["BM25", "Best Match 25 (keyword ranking)"], ["CRAG", "Corrective Retrieval-Augmented Generation"],
        ["KB", "Knowledge base"], ["LLM", "Large language model"], ["MRR", "Mean reciprocal rank"],
        ["NLI", "Natural language inference"], ["RAG", "Retrieval-augmented generation"],
        ["RAGAS", "Retrieval-Augmented Generation Assessment"], ["RRF", "Reciprocal Rank Fusion"],
        ["RQ", "Research question"], ["SHA-256", "Secure Hash Algorithm (file fingerprint)"],
    ], "Abbreviations used in this report.", [0.3, 0.7])


def chapters(b: Builder, D, A: Path):
    C.front_matter(b, D)                 # abstract
    X.declarations(b)
    V.section1(b, D)                     # 1 introduction
    X.structure(b)
    X.literature(b, D)                   # 2 literature review
    V.section2(b, D, A)                  # 3 research methodology
    C.ch_changes(b, D)                   # 4 changes from the proposal
    V.section3(b, D, A)                  # 5 experimental design
    X.environment(b, D)
    C.ch_data(b, D)                      # 6 data understanding, exploration, dictionary
    X.data_extra(b, D, A)
    C.ch_kb(b, D, A)                     # 7 knowledge base
    X.kb_extra(b, D)
    C.ch_index(b, D, A)                  # 8 indexing and pilot
    X.index_extra(b, D)
    C.ch_golden(b, D, A)                 # 9 golden dataset
    X.golden_extra(b, D)
    V.section4(b, D)                     # 10 metrics and formulas
    X.evaluation_impl(b, D, A)           # 11 evaluation implementation
    V.section5(b, D, A)                  # 12 shared foundation, 13-19 experiments 1-7
    X.results(b, D, A)                   # 20 results by research question
    X.error_analysis(b, D)               # 21 error analysis
    C.ch_audit(b, D, A)                  # 22 metric audit
    X.discussion(b, D)                   # 23
    X.limitations(b, D)                  # 24
    X.conclusion(b, D)                   # 25
    X.references(b)
    C.appendices(b, D)                   # A-D
    X.appendix_questions(b, D)
    X.appendix_per_question(b, D)
    X.appendix_config(b, D)


def build(run_id: str):
    D = data.load(ROOT, run_id)
    D["n_val_cases"], D["n_tests"] = count_tests()
    A = ROOT / "docs" / "report" / "assets"
    make_figures(D, A)

    # Pass 1: collect figure/table captions for the lists.
    probe = Builder()
    chapters(probe, D, A)

    b = Builder()
    title_page(b, D)
    b.raw(NextPageTemplate("main"))
    b.ch = 0
    lists_and_abbrev(b, probe.figures, probe.tables)
    b.ch, b.fig_n, b.tab_n = 0, 0, 0
    b.figures, b.tables = [], []
    chapters(b, D, A)

    out = ROOT / "docs" / "final_thesis_report.pdf"
    doc = ThesisDoc(out, "Final Thesis Report - B. Sahithi", author="Busetty Sahithi", subject=TITLE)
    doc.multiBuild(b.story)
    print(f"wrote {out}  ({len(probe.figures)} figures, {len(probe.tables)} tables, "
          f"{getattr(probe, 'eq_n', 0)} equations, {D['n_tests']} tests, {D['n_val_cases']} validation cases)")
    print("implementation words per experiment:")
    for cond, n in V.WORDS.items():
        print(f"  {V.E[cond][0]:<6} {V.E[cond][1]:<26} {n:>4} words  {'OK' if 600 <= n <= 800 else 'OUT OF RANGE'}")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "20261004-021253-eval-120q-groq-20d6c877cfed")
