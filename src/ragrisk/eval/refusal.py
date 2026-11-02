"""Deterministic refusal detection (EXPERIMENTAL_DESIGN §7)."""
from __future__ import annotations

import re
from difflib import SequenceMatcher

from ragrisk.constants import REFUSAL

CITATION_RE = re.compile(r"\[((?:ORD|SHIP|SEG|MKT|REG|PROF|YEAR|DEPT|CAT)-[A-Za-z0-9\-#]+)\]")
# GPT-OSS sometimes cites with CJK/full-width brackets (【ORD-1】, ［ORD-1］); normalise before matching.
_BRACKETS = str.maketrans({"【": "[", "】": "]", "［": "[", "］": "]", "〔": "[", "〕": "]"})


def normalize_citations(text: str) -> str:
    return text.translate(_BRACKETS)
REFUSAL_PATTERNS = [
    r"cannot answer", r"can't answer", r"unable to answer", r"not enough information",
    r"does not contain (?:enough|the|any) information", r"no (?:relevant )?information (?:is|was) (?:available|provided)",
    r"insufficient (?:information|evidence)",
]


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", s.lower()).split())


def is_refusal(answer: str) -> bool:
    a = _norm(answer)
    ref = _norm(REFUSAL)
    if not a:
        return True
    if ref in a:
        return True
    if SequenceMatcher(None, a, ref).ratio() >= 0.85:
        return True
    has_citation = bool(CITATION_RE.search(normalize_citations(answer)))
    return not has_citation and any(re.search(p, answer, re.I) for p in REFUSAL_PATTERNS)
