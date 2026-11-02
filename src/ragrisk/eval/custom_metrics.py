"""Deterministic (non-LLM) metrics: answer correctness, numerical accuracy,
citation accuracy, evidence hit/recall and refusal outcomes.

Definitions are fixed in EXPERIMENTAL_DESIGN.md §7 before the main run.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

import numpy as np

from ragrisk.kb.verify import NUM_RE

from .refusal import CITATION_RE, normalize_citations

TOKEN_RE = re.compile(r"[a-z0-9]+(?:\.[0-9]+)?")


# ---------------------------------------------------------------- answer correctness

def _tokens(text: str) -> list[str]:
    text = CITATION_RE.sub(" ", normalize_citations(text)).lower().replace(",", "")
    return TOKEN_RE.findall(text)


def token_f1(pred: str, ref: str) -> float:
    p, r = _tokens(pred), _tokens(ref)
    if not p or not r:
        return 0.0
    common = sum((Counter(p) & Counter(r)).values())
    if common == 0:
        return 0.0
    prec, rec = common / len(p), common / len(r)
    return 2 * prec * rec / (prec + rec)


def answer_correctness(pred: str, ref: str, sim: float, beta: float) -> float:
    """beta * SemanticSim + (1 - beta) * token-F1 (proposal §7.11.2)."""
    return beta * max(0.0, sim) + (1 - beta) * token_f1(pred, ref)


# ---------------------------------------------------------------- numbers

def extract_numbers(text: str, exclude: set[float], strip_names: list[str]) -> list[str]:
    """Numbers in an answer, excluding citation IDs, order IDs and numbers copied from the question."""
    text = CITATION_RE.sub(" ", normalize_citations(text))
    for n in strip_names:
        text = text.replace(n, " ")
    toks = NUM_RE.findall(text)
    return [t for t in toks if float(t.replace(",", "")) not in exclude]


def _close(tok: str, ref: float) -> bool:
    t = tok.replace(",", "")
    v = float(t)
    decimals = len(t.split(".")[1]) if "." in t else 0
    # Same value at the printed precision; sign-insensitive for "x days earlier/lower" phrasing.
    tol = 0.5 * 10 ** -decimals + 1e-6
    return abs(v - ref) <= tol or abs(abs(v) - abs(ref)) <= tol


def numerical_accuracy(answer: str, reference_numbers: list[float], question: str,
                       strip_names: list[str], id_numbers: set[float] | None = None,
                       evidence_numbers: list[float] | None = None) -> dict[str, float | None]:
    """precision = generated numbers that are TRUE, i.e. match a reference number or a number in the
    golden evidence documents (extra correct facts from the evidence are not errors);
    recall = reference numbers reproduced.

    Excluded from the generated numbers: numbers copied from the question, and order IDs
    (`id_numbers`) unless that value is itself a reference number."""
    q_nums = {float(t.replace(",", "")) for t in NUM_RE.findall(question)}
    refs = [r for r in reference_numbers if r not in q_nums]
    ids = {i for i in (id_numbers or set()) if i not in set(reference_numbers)}
    gen = extract_numbers(answer, q_nums | ids, strip_names)
    truth = refs + list(evidence_numbers or [])
    precision = (sum(any(_close(g, t) for t in truth) for g in gen) / len(gen)) if gen else None
    recall = (sum(any(_close(g, r) for g in gen) for r in refs) / len(refs)) if refs else None
    return {"num_precision": precision, "num_recall": recall, "n_generated_numbers": len(gen),
            "n_reference_numbers": len(refs)}


# ---------------------------------------------------------------- citations and retrieval

def citation_metrics(answer: str, retrieved_ids: list[str], evidence_ids: list[str]) -> dict[str, Any]:
    cited = [c.split("#")[0] for c in CITATION_RE.findall(normalize_citations(answer))]
    if not cited:
        return {"n_citations": 0, "citation_validity": None, "citation_support": None}
    return {
        "n_citations": len(cited),
        "citation_validity": sum(c in retrieved_ids for c in cited) / len(cited),   # proposal definition
        "citation_support": sum(c in evidence_ids for c in cited) / len(cited),     # vs golden evidence
    }


def retrieval_metrics(retrieved_ids: list[str], evidence_ids: list[str]) -> dict[str, float | None]:
    if not evidence_ids:
        return {"evidence_hit": None, "evidence_recall": None, "evidence_mrr": None}
    ranks = [retrieved_ids.index(e) + 1 for e in evidence_ids if e in retrieved_ids]
    return {
        "evidence_hit": float(bool(ranks)),
        "evidence_recall": len(ranks) / len(evidence_ids),
        "evidence_mrr": 1.0 / min(ranks) if ranks else 0.0,
    }


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
