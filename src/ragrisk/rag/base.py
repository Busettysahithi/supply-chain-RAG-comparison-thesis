"""Pipeline interface. `answer()` is shared code: only `retrieve()` differs between
architectures, which is what makes RAG architecture the sole independent variable."""
from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Protocol

from ragrisk.eval.refusal import is_refusal

from .prompt import answer_messages
from .resources import Resources


class Generator(Protocol):
    model: str

    def chat(self, messages: list[dict[str, str]], *, call_role: str,
             max_tokens: int | None = None) -> dict[str, Any]: ...


@dataclass
class Chunk:
    doc_id: str
    text: str
    score: float
    rank: int


@dataclass
class Retrieval:
    chunks: list[Chunk]
    timing_ms: dict[str, float] = field(default_factory=dict)
    llm_calls: list[dict[str, Any]] = field(default_factory=list)   # query_rewrite calls only
    extra: dict[str, Any] = field(default_factory=dict)


def _ms(t0: float) -> float:
    return round((time.perf_counter() - t0) * 1000, 2)


class Pipeline(ABC):
    name: str

    def __init__(self, res: Resources, generator: Generator, cfg: dict[str, Any]):
        self.res, self.gen, self.cfg = res, generator, cfg
        self.k = cfg["retrieval"]["k"]

    @abstractmethod
    def retrieve(self, question: str) -> Retrieval: ...

    def _chunks(self, ranked: list[tuple[str, float]]) -> list[Chunk]:
        return [Chunk(d, self.res.text(d), round(float(s), 6), i + 1) for i, (d, s) in enumerate(ranked[: self.k])]

    def answer(self, question: str) -> dict[str, Any]:
        t_start = time.perf_counter()
        r = self.retrieve(question)
        messages = answer_messages(question, [c.text for c in r.chunks])
        gen = self.gen.chat(messages, call_role="answer_generation")
        answer = gen["text"]
        timing = {"retrieval": 0.0, "expansion": 0.0, "rerank": 0.0, "grading": 0.0, **r.timing_ms,
                  "generation": gen["latency_ms"]}
        timing["total"] = _ms(t_start) if not gen.get("cached") else round(sum(timing.values()), 2)

        def tok(role, key):
            """Token sum over retrieval-stage LLM calls of one role (None when there were none)."""
            vals = [c["usage"].get(key) for c in r.llm_calls if c.get("call_role") == role]
            return sum(v for v in vals if v is not None) if any(v is not None for v in vals) else None

        return {
            "pipeline": self.name,
            "question": question,
            "retrieved": [vars(c) for c in r.chunks],
            "retrieved_ids": [c.doc_id for c in r.chunks],
            "answer": answer,
            "refused": is_refusal(answer),
            "finish_reason": gen.get("finish_reason"),
            "timing_ms": timing,
            "tokens": {
                "answer_prompt": gen["usage"]["prompt"], "answer_completion": gen["usage"]["completion"],
                "answer_reasoning": gen["usage"].get("reasoning"),
                "rewrite_prompt": tok("query_rewrite", "prompt"),
                "rewrite_completion": tok("query_rewrite", "completion"),
                "rewrite_reasoning": tok("query_rewrite", "reasoning"),
                "grade_prompt": tok("retrieval_grade", "prompt"),
                "grade_completion": tok("retrieval_grade", "completion"),
                "grade_reasoning": tok("retrieval_grade", "reasoning"),
            },
            "prompt_messages": messages,   # exact system + user messages sent to the generator
            "llm_calls": r.llm_calls + [{k: gen.get(k) for k in
                                         ("call_role", "usage", "latency_ms", "cached", "finish_reason",
                                          "system_fingerprint", "model")}],
            "cached": bool(gen.get("cached")) or any(c.get("cached") for c in r.llm_calls),
            "extra": r.extra,
            "model": self.gen.model,
        }
