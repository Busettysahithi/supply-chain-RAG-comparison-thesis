"""KB integrity tests against the built artefacts (skipped until scripts 01-02 have run)."""
import copy
import re

import pytest

from ragrisk.config import load_config
from ragrisk.io_utils import read_golden, read_jsonl
from ragrisk.kb import fmt
from ragrisk.kb.verify import verify_kb

CFG = load_config()
SRC = CFG["paths"]["golden_source_dir"]
KB = CFG["paths"]["kb_dir"] / "documents.jsonl"

pytestmark = pytest.mark.skipif(not KB.exists(), reason="run scripts/01 and 02 first")


@pytest.fixture(scope="module")
def built():
    return (
        read_jsonl(KB),
        read_golden(SRC / "golden_source_full.csv"),
        read_golden(SRC / "golden_source_orders.csv"),
    )


def _verify(docs, full, orders):
    return verify_kb(docs, full, orders, CFG["kb"], CFG["sample"]["n_orders"])


def test_kb_shape(built):
    docs, _, _ = built
    assert len(docs) == 100
    assert sum(d["doc_type"] == "order" for d in docs) == 50
    assert len({d["doc_id"] for d in docs}) == 100
    for d in docs:
        assert d["text"].startswith(f"[{d['doc_id']}]")
        if d["doc_type"] != "order":
            assert 180 <= fmt.word_count(d["text"]) <= 220


def test_built_kb_verifies(built):
    assert _verify(*built)["ok"]


def _perturb_first_decimal(text: str) -> str:
    """Change the first 2-dp number after the doc-id by +1.00."""
    m = re.search(r"(?<=\s)(\d[\d,]*\.\d\d)\b", text)
    old = m.group(1)
    new = fmt.money(float(old.replace(",", "")) + 1)
    return text[: m.start()] + new + text[m.end():]


@pytest.mark.parametrize("doc_type", ["order", "category"])
def test_verifier_catches_wrong_number(built, doc_type):
    docs, full, orders = built
    bad = copy.deepcopy(docs)
    target = next(d for d in bad if d["doc_type"] == doc_type)
    target["text"] = _perturb_first_decimal(target["text"])
    report = _verify(bad, full, orders)
    assert not report["ok"]
    assert any(target["doc_id"] in e for e in report["errors"])


def test_verifier_catches_wrong_late_rate(built):
    docs, full, orders = built
    bad = copy.deepcopy(docs)
    target = next(d for d in bad if d["doc_id"] == "SHIP-first-class")
    target["text"] = target["text"].replace("95.3%", "93.5%")
    assert not _verify(bad, full, orders)["ok"]


def test_no_pii_columns_in_golden_source(built):
    _, full, _ = built
    banned = {"customer_fname", "customer_lname", "customer_email", "customer_password",
              "customer_street", "customer_zipcode", "customer_id"}
    assert not banned & {c.lower() for c in full.columns}
