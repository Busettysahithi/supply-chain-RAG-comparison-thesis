"""Validation of the non-LLM faithfulness metric on known-true and deliberately hallucinated answers.
These cases are reported in the thesis as evidence that the metric separates supported from
unsupported claims (and document its known limitation)."""
import pytest

from ragrisk.config import load_config
from ragrisk.experiment import load_docs, strip_names
from ragrisk.index.embed import get_embedder

CFG = load_config()
pytestmark = pytest.mark.skipif(not (CFG["paths"]["kb_dir"] / "documents.jsonl").exists(), reason="KB not built")


@pytest.fixture(scope="module")
def setup():
    from ragrisk.eval.ragas_eval import NLIFaithfulness
    e = CFG["evaluation"]
    nli = NLIFaithfulness(e["nli_model"], e["entailment_threshold"], strip_names(CFG),
                          get_embedder(CFG["embedding"]["model"]))
    return nli, load_docs(CFG)


CASES = [  # (answer, evidence doc ids, expected faithfulness)
    ("The order was placed on 27 March 2015 and was shipped on 27 March 2015 [ORD-5843].", ["ORD-5843"], 1.0),
    ("The order was placed on 21 March 2015 and was shipped on 27 March 2015 [ORD-5843].", ["ORD-5843"], 0.0),
    ("Order 5843 was delivered on time [ORD-5843].", ["ORD-5843"], 0.0),
    ("Order 5843 was shipped by First Class [ORD-5843].", ["ORD-5843"], 0.0),
    ("The order was placed on 27 March 2015. It was delayed by a storm in Honduras [ORD-5843].", ["ORD-5843"], 0.5),
    ("First Class has a late-delivery rate of 95.3%, whereas Standard Class has 38.1%.",
     ["SHIP-first-class", "SHIP-standard-class"], 1.0),
    ("First Class has a late-delivery rate of 38.1%, whereas Standard Class has 95.3%.",
     ["SHIP-first-class", "SHIP-standard-class"], 0.0),
    ("Western Europe has a late-delivery rate of 55.8%, while Central America has a late-delivery rate of 54.8%. "
     "Western Europe therefore has the higher late-delivery rate.", ["REG-western-europe", "REG-central-america"], 1.0),
    # Paraphrase of a multi-number fact (was a false negative with long premises)
    ("For the Europe market, the average scheduled shipping time was 2.92 days and the average actual shipping time "
     "was 3.49 days, giving an average difference of +0.57 days (actual minus scheduled) [MKT-europe].", ["MKT-europe"], 1.0),
    ("In Europe, the average actual shipping time was 4.10 days [MKT-europe].", ["MKT-europe"], 0.0),
    ("In Europe, First Class had a late-delivery rate of 38.0% [MKT-europe].", ["MKT-europe"], 0.0),
    # Cross-document numeric claims naming both entities (true vs swapped values)
    ("Net sales fell from 10,610,909.92 in 2017 to 297,952.05 in the January-only 2018 sample.",
     ["YEAR-2017", "YEAR-2018"], 1.0),
    ("Net sales rose from 297,952.05 in 2017 to 10,610,909.92 in 2018.", ["YEAR-2017", "YEAR-2018"], 0.0),
    ("Net sales rose from 10,610,909.92 in 2017 to 297,952.05 in 2018.", ["YEAR-2017", "YEAR-2018"], 0.0),  # wrong direction
    ("Western Europe had a late-delivery rate of 55.8%, compared with 54.8% for Central America.",
     ["REG-western-europe", "REG-central-america"], 1.0),
    ("Western Europe had a late-delivery rate of 54.8%, compared with 55.8% for Central America.",
     ["REG-western-europe", "REG-central-america"], 0.0),
    # Pronoun-aware: the second sentence refers back to the years named in the first
    ("Net sales fell from 10,610,909.92 in 2017 to 297,952.05 in 2018. "
     "Total profit dropped from 1,304,085.11 to 33,841.89 over the same comparison.",
     ["YEAR-2017", "YEAR-2018"], 1.0),
    ("Net sales fell from 10,610,909.92 in 2017 to 297,952.05 in 2018. "
     "Total profit rose from 33,841.89 to 1,304,085.11 over the same comparison.",   # swapped values
     ["YEAR-2017", "YEAR-2018"], 0.5),
    ("Net sales fell from 10,610,909.92 in 2017 to 297,952.05 in 2018. "
     "Total profit dropped from 1,500,000.00 to 33,841.89 over the same comparison.",  # invented value
     ["YEAR-2017", "YEAR-2018"], 0.5),
    # Markdown list answer: each item is its own claim
    ("The most frequent products in the Accessories category are:\n\n"
     "- Team Golf St. Louis Cardinals Putter Grip (313 items)\n"
     "- Team Golf Tennessee Volunteers Putter Grip (300 items)",
     ["CAT-accessories"], 1.0),
]


@pytest.mark.parametrize("answer,doc_ids,expected", CASES)
def test_faithfulness_cases(setup, answer, doc_ids, expected):
    nli, docs = setup
    r = nli.score(answer, [docs[d]["text"] for d in doc_ids])
    assert r["score"] == pytest.approx(expected)


def test_claim_splitting():
    from ragrisk.eval.ragas_eval import answer_sentences
    assert answer_sentences("A has 5.0% [MKT-a], while B has 6.0%. C has net sales of 1.00 and a profit of 2.00.") == [
        "A has 5.0%.", "B has 6.0%.", "C has net sales of 1.00 and a profit of 2.00."]


def test_numbers_true_if_in_reference_or_evidence():
    from ragrisk.eval.custom_metrics import numerical_accuracy
    ans = "The late rate was 55.5% and late items averaged a profit of 18.66 [DEPT-fitness]."
    m = numerical_accuracy(ans, [55.5], "Fitness?", [], evidence_numbers=[55.5, 18.66, 18.92])
    assert m["num_precision"] == 1.0 and m["num_recall"] == 1.0
    m = numerical_accuracy("The late rate was 57.0%.", [55.5], "Fitness?", [], evidence_numbers=[55.5, 18.66])
    assert m["num_precision"] == 0.0


def test_list_items_become_claims():
    from ragrisk.eval.ragas_eval import answer_sentences
    claims = answer_sentences("Top products are:\n\n- **Grip A** (313 items)\n- Grip B (300 items)\n\nThese lead [CAT-x].")
    assert claims == ["Top products are Grip A (313 items).", "Top products are Grip B (300 items)."]


def test_doc_entity():
    from ragrisk.eval.ragas_eval import doc_entity
    assert doc_entity("[YEAR-2017] Yearly summary: 2017.") == "2017"
    assert doc_entity("[ORD-5843] Order-level record: order 5843.") == "5843"
    assert doc_entity("[REG-western-europe] Region summary: Western Europe.") == "Western Europe"
