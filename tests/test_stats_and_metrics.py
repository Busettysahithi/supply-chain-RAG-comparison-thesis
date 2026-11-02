import numpy as np
import pandas as pd
import pytest

from ragrisk.constants import REFUSAL
from ragrisk.eval.custom_metrics import citation_metrics, numerical_accuracy, retrieval_metrics, token_f1
from ragrisk.eval.refusal import is_refusal
from ragrisk.rag.hybrid import rrf
from ragrisk.rag.multiquery import merge_max
from ragrisk.rag.prompt import parse_rewrites
from ragrisk.stats.tests import cochran, friedman, mcnemar_pairs, rank_biserial, wilcoxon_pairs


# ---------------------------------------------------------------- retrieval maths

def test_rrf_scores_and_tiebreak():
    fused = rrf([["a", "b", "c"], ["b", "a", "d"]], c=60)
    scores = dict(fused)
    assert scores["a"] == pytest.approx(1 / 61 + 1 / 62)
    assert scores["b"] == pytest.approx(1 / 62 + 1 / 61)
    assert [d for d, _ in fused][:2] == ["a", "b"]          # equal score -> doc_id order
    assert scores["d"] == pytest.approx(1 / 63)


def test_merge_max_keeps_best_score_per_doc():
    merged = merge_max([[("x", 0.5), ("y", 0.4)], [("y", 0.9), ("z", 0.1)]])
    assert merged == [("y", 0.9), ("x", 0.5), ("z", 0.1)]


def test_parse_rewrites_strips_numbering_and_original():
    text = "1. What is A?\n- What is B?\nWhat is the question?\n\n3) What is C?"
    assert parse_rewrites(text, 3, "What is the question?") == ["What is A?", "What is B?", "What is C?"]


# ---------------------------------------------------------------- refusal and metrics

def test_refusal_detection():
    assert is_refusal(REFUSAL)
    assert is_refusal("I cannot answer this question because the retrieved DataCo evidence does not contain enough information")
    assert is_refusal("")
    assert not is_refusal("The late-delivery rate was 95.3% [SHIP-first-class].")
    assert not is_refusal("There is not enough information about X, but Y was 5.0% [MKT-europe].")


def test_numerical_accuracy_excludes_question_numbers_and_citations():
    m = numerical_accuracy("Order 3444 had profit 127.70 and net sales 296.98 [ORD-3444].",
                           [127.70, 296.98], "What was the profit of order 3444?", [])
    assert m["num_precision"] == 1.0 and m["num_recall"] == 1.0
    wrong = numerical_accuracy("Profit was 120.00 [ORD-3444].", [127.70], "Order 3444?", [])
    assert wrong["num_precision"] == 0.0 and wrong["num_recall"] == 0.0


def test_fullwidth_citations_and_order_id_exclusion():
    ans = "Order 5843 was placed on 27 March 2015 and shipped on 27 March 2015【ORD-5843】."
    c = citation_metrics(ans, ["ORD-5843"], ["ORD-5843"])
    assert c["n_citations"] == 1 and c["citation_support"] == 1.0
    m = numerical_accuracy(ans, [27.0, 2015.0, 27.0, 2015.0], "Same Day to Honduras?", [], {5843.0})
    assert m["num_precision"] == 1.0


def test_citation_and_retrieval_metrics():
    c = citation_metrics("A [SHIP-first-class]. B [MKT-europe].", ["SHIP-first-class", "X"], ["MKT-europe"])
    assert c["citation_validity"] == 0.5 and c["citation_support"] == 0.5
    r = retrieval_metrics(["a", "b", "c"], ["c", "z"])
    assert r == {"evidence_hit": 1.0, "evidence_recall": 0.5, "evidence_mrr": pytest.approx(1 / 3)}


def test_token_f1():
    assert token_f1("late rate 95.3%", "late rate 95.3%") == 1.0
    assert token_f1("abc", "xyz") == 0.0


# ---------------------------------------------------------------- statistics

def test_rank_biserial_extremes():
    x = np.array([2.0, 3, 4, 5])
    assert rank_biserial(x, x - 1) == 1.0
    assert rank_biserial(x - 1, x) == -1.0


def test_friedman_and_wilcoxon_detect_clear_difference():
    rng = np.random.default_rng(0)
    base = rng.uniform(0, 0.5, 60)
    wide = pd.DataFrame({"a": base, "b": base + 0.3 + rng.normal(0, 0.02, 60), "c": base + rng.normal(0, 0.02, 60)})
    f = friedman(wide)
    assert f["p"] < 1e-6 and 0 < f["kendall_w"] <= 1
    w = wilcoxon_pairs(wide).set_index(["a", "b"])
    assert w.loc[("a", "b"), "significant"] and w.loc[("a", "b"), "rank_biserial"] == -1.0
    assert "p_holm" in w.columns


def test_cochran_and_mcnemar():
    wide = pd.DataFrame({"a": [1] * 30 + [0] * 10, "b": [0] * 30 + [1] * 10})
    q = cochran(wide)
    assert q["p"] < 0.01
    m = mcnemar_pairs(wide).iloc[0]
    assert m["b_count"] == 30 and m["c_count"] == 10 and not m["exact"]
    assert m["odds_ratio"] == 3.0 and m["cohens_g"] == pytest.approx(0.25)
