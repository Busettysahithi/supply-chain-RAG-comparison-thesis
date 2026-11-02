"""Golden evaluation set authoring with Gemini + deterministic validation.

Gemini writes the *language* (question, reference answer, atomic claims) from a
pandas fact sheet. Code then enforces:
  * every number in the reference answer / claims comes from the fact sheet,
  * every answer-fact number is reproduced in the reference answer,
  * the question does not leak answer numbers,
  * no document IDs, no causal wording,
  * unanswerable questions name an entity/attribute that is absent from the KB.
Failed outputs are regenerated with the validation errors fed back (max 3 tries).
"""
from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from typing import Any

import numpy as np

from ragrisk.constants import CAUSAL_PATTERNS, REFUSAL
from ragrisk.kb.verify import NUM_RE, _matches

from .facts import FactSheet

SYSTEM = (
    "You write evaluation questions for a benchmark of question-answering systems over the DataCo "
    "supply-chain dataset. Each question is about supply-chain delivery risk and is written the way "
    "a supply-chain or logistics manager would ask it. You follow the rules exactly."
)

ANSWERABLE_RULES = """\
Rules:
1. Write ONE natural question that can be answered completely and only from the FACTS below.
2. The question may use CONTEXT values (names, IDs, filters). It must NOT contain any ANSWER value.
3. Write the reference answer in 1-4 sentences. It must state EVERY ANSWER fact, copying each value
   exactly as written (same digits, rounding, commas, % signs and units). Do not compute new numbers,
   do not round, do not add any fact that is not listed.
4. Describe observed patterns only. Never claim causation (do not use: because, caused, due to,
   leads to, results in, drives).
5. Never mention document IDs, "fact sheet", "knowledge base" or "dataset documents".
6. reference_claims: the reference answer split into short atomic factual sentences, one fact each.
"""

UNANSWERABLE_RULES = """\
Rules:
1. Write ONE natural question that asks specifically for the REQUESTED INFORMATION about the SUBJECT.
2. It must read like a normal business question; do not hint that the information may be missing.
3. Name the subject exactly as written.
4. Return reference_answer as an empty string and reference_claims as an empty list.
"""

SCHEMA = {
    "type": "object",
    "properties": {
        "question": {"type": "string"},
        "reference_answer": {"type": "string"},
        "reference_claims": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["question", "reference_answer", "reference_claims"],
}

DOC_ID_IN_TEXT = re.compile(r"\b(ORD|SHIP|SEG|MKT|REG|PROF|YEAR|DEPT|CAT)-[A-Za-z0-9-]+")


def build_prompt(s: FactSheet, feedback: list[str] | None = None) -> str:
    lines = [f"QUESTION TYPE: {s.qtype}", f"TASK: {s.guidance}", ""]
    if s.answerable:
        lines.append(ANSWERABLE_RULES)
        lines.append("CONTEXT (may appear in the question):")
        lines += [f"- {lab}: {val}" for lab, val in s.context]
        lines.append("ANSWER FACTS (must all appear in the reference answer, none in the question):")
        lines += [f"- {lab}: {val}" for lab, val in s.answer]
    else:
        lines.append(UNANSWERABLE_RULES)
        lines += [f"{lab.upper()}: {val}" for lab, val in s.context]
    if feedback:
        lines += ["", "Your previous attempt was rejected for these reasons; fix all of them:"]
        lines += [f"- {e}" for e in feedback]
    return "\n".join(lines)


# ---------------------------------------------------------------- validation

def _numbers(text: str, strip_names: list[str]) -> list[str]:
    for n in strip_names:
        text = text.replace(n, " ")
    return NUM_RE.findall(text)


def _values(facts: list[tuple[str, str]], strip_names: list[str]) -> np.ndarray:
    vals = []
    for _, v in facts:
        vals += [float(t.replace(",", "")) for t in _numbers(v, strip_names)]
    return np.array(vals, dtype=float)


def validate(s: FactSheet, out: dict[str, Any], strip_names: list[str], kb_text_lower: str) -> list[str]:
    errs: list[str] = []
    q = (out.get("question") or "").strip()
    a = (out.get("reference_answer") or "").strip()
    claims = [c for c in out.get("reference_claims") or [] if c.strip()]
    if not q.endswith("?"):
        errs.append("the question must be a single question ending with '?'")
    if DOC_ID_IN_TEXT.search(q) or DOC_ID_IN_TEXT.search(a):
        errs.append("do not mention document IDs")

    if not s.answerable:
        ql = q.lower()
        if s.unanswerable_kind == "absent_entity" and not any(t.lower() in ql for t in s.absent_terms):
            errs.append(f"the question must name '{s.absent_terms[0]}' exactly")
        for t in s.absent_terms:  # ground truth: the term really is absent from the KB
            if s.unanswerable_kind == "absent_entity" and re.search(rf"\b{re.escape(t.lower())}\b", kb_text_lower):
                errs.append(f"INTERNAL: '{t}' occurs in the KB; not unanswerable")
        return errs

    if not a:
        errs.append("reference_answer is empty")
    if not claims:
        errs.append("reference_claims is empty")
    for pat in CAUSAL_PATTERNS:
        if re.search(pat, a, re.I):
            errs.append(f"causal wording matching '{pat}' is not allowed")

    all_vals = _values(s.context + s.answer, strip_names)
    ctx_vals = _values(s.context, strip_names)
    for tok in _numbers(a, strip_names) + [t for c in claims for t in _numbers(c, strip_names)]:
        if not _matches(tok, all_vals):
            errs.append(f"number {tok} is not in the facts; copy numbers exactly and do not compute new ones")
    for tok in _numbers(q, strip_names):
        if not _matches(tok, ctx_vals):
            errs.append(f"the question contains {tok}, which is an answer value or not in the context")
    a_norm = a.replace(",", "")
    a_lower = " ".join(a.lower().split())
    for lab, val in s.answer:
        nums = _numbers(val, strip_names)
        for tok in nums:
            if tok.replace(",", "") not in a_norm:
                errs.append(f"answer fact '{lab}: {val}' is missing value {tok} in the reference answer")
        if not nums and " ".join(val.lower().split()) not in a_lower:
            errs.append(f"answer fact '{lab}: {val}' must appear verbatim in the reference answer")
    return sorted(set(errs))


# ---------------------------------------------------------------- authoring loop

def author_one(client, s: FactSheet, strip_names: list[str], kb_text_lower: str,
               max_attempts: int = 3) -> dict[str, Any]:
    feedback: list[str] | None = None
    log: list[dict[str, Any]] = []
    for attempt in range(1, max_attempts + 1):
        prompt = build_prompt(s, feedback)
        resp = client.generate(prompt, system=SYSTEM, json_schema=SCHEMA, tag=f"golden:{s.qid}")
        out = resp["json"] or {}
        errs = validate(s, out, strip_names, kb_text_lower)
        log.append({"attempt": attempt, "prompt": prompt, "output": out, "errors": errs,
                    "usage": resp["usage"], "cached": resp["cached"]})
        if not errs:
            return {"ok": True, "output": out, "attempts": attempt, "log": log}
        if any(e.startswith("INTERNAL") for e in errs):
            break
        feedback = errs
    return {"ok": False, "output": None, "attempts": len(log), "log": log}


def to_record(s: FactSheet, out: dict[str, Any], attempts: int, model: str,
              strip_names: list[str]) -> dict[str, Any]:
    ref = out["reference_answer"].strip() if s.answerable else REFUSAL
    return {
        "qid": s.qid,
        "split": s.split,
        "type": s.qtype,
        "subtype": s.subtype,
        "question": out["question"].strip(),
        "reference_answer": ref,
        "reference_claims": [c.strip() for c in out["reference_claims"]] if s.answerable else [],
        "reference_numbers": [float(t.replace(",", "")) for t in _numbers(ref, strip_names)] if s.answerable else [],
        "evidence_doc_ids": s.evidence_doc_ids,
        "answerable": s.answerable,
        "unanswerable_kind": s.unanswerable_kind,
        "facts": {"context": s.context, "answer": s.answer},
        "pandas_query": s.pandas_query,
        "author_model": model,
        "attempts": attempts,
        "fact_sheet_hash": s.sheet_hash(),
    }


def author_all(client, sheets: list[FactSheet], strip_names: list[str], kb_text_lower: str,
               workers: int = 6) -> list[tuple[FactSheet, dict[str, Any]]]:
    """Author every sheet. A quota-blocked sheet is returned as pending (not failed);
    completed calls are cached, so re-running resumes where it stopped."""
    from ragrisk.llm.gemini import DailyQuotaExceeded

    def one(s: FactSheet) -> dict[str, Any]:
        try:
            return author_one(client, s, strip_names, kb_text_lower)
        except DailyQuotaExceeded as e:
            return {"ok": False, "pending": True, "output": None, "attempts": 0, "log": [], "error": str(e)}

    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(one, sheets))
    return list(zip(sheets, results))


def sheet_dict(s: FactSheet) -> dict[str, Any]:
    return asdict(s)
