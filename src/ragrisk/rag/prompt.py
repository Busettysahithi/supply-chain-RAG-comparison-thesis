"""Prompt construction shared by all five conditions (only the context block differs)."""
from __future__ import annotations

import re
from functools import lru_cache

from ragrisk.config import PROJECT_ROOT
from ragrisk.constants import REFUSAL

PROMPT_DIR = PROJECT_ROOT / "configs" / "prompts"
NO_DOCUMENTS = "No documents were retrieved."


@lru_cache(maxsize=None)
def _read(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8").strip()


def answer_system_prompt() -> str:
    return _read("system_answer.txt").format(refusal=REFUSAL)


def answer_messages(question: str, contexts: list[str]) -> list[dict[str, str]]:
    """contexts: document texts (each starts with its [DOC-ID]); empty for the baseline."""
    block = "\n\n".join(contexts) if contexts else NO_DOCUMENTS
    user = f"Documents:\n\n{block}\n\nQuestion: {question}"
    return [{"role": "system", "content": answer_system_prompt()}, {"role": "user", "content": user}]


def rewrite_messages(question: str, n: int) -> list[dict[str, str]]:
    return [{"role": "system", "content": _read("multiquery_expand.txt").format(n=n)},
            {"role": "user", "content": question}]


def parse_rewrites(text: str, n: int, original: str) -> list[str]:
    """One rephrasing per line; strips numbering/bullets, drops empties and copies of the original."""
    out: list[str] = []
    for line in text.splitlines():
        q = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", line).strip().strip('"')
        if q and q.lower() != original.strip().lower() and q not in out:
            out.append(q)
    return out[:n]
