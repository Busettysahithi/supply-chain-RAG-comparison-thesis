"""Groq client for GPT-OSS 120B: multi-key rotation, retries, disk cache, per-call usage and latency.

Every call carries a `call_role` ("query_rewrite" or "answer_generation") so
Multi-Query rewriting is logged separately from answer generation.

Rate limits: a per-day limit (requests/tokens per day) removes that key for the
rest of the run; a per-minute limit moves to the next key immediately; when
every remaining key is throttled the client backs off.
"""
from __future__ import annotations

import itertools
import random
import re
import threading
import time
from typing import Any

import groq
from groq import Groq

from ragrisk.config import PROJECT_ROOT

from .cache import DiskCache
from .env import groq_keys, groq_model

RETRYABLE = ("429", "500", "502", "503", "504", "rate_limit", "Rate limit", "timeout", "timed out", "overloaded",
             "Connection", "connection")
# Transient failures, matched by type (robust to SDK message wording).
TRANSIENT_ERRORS = (groq.APITimeoutError, groq.APIConnectionError, groq.RateLimitError, groq.InternalServerError)


class GroqDailyQuotaExceeded(RuntimeError):
    """Every key hit its per-day limit."""


class GroqClient:
    def __init__(self, settings: dict[str, Any], cache_dir: str = "data/cache/groq", max_retries: int = 12):
        self.model = settings.get("model") or groq_model()
        self.settings = settings
        self.clients = [Groq(api_key=k, max_retries=0) for k in groq_keys()]
        self._cycle = itertools.cycle(range(len(self.clients)))
        self._lock = threading.Lock()
        self._exhausted: set[int] = set()
        self.cache = DiskCache(PROJECT_ROOT / cache_dir)
        self.max_retries = max_retries

    def _next(self) -> tuple[int, Groq]:
        with self._lock:
            for _ in range(len(self.clients)):
                i = next(self._cycle)
                if i not in self._exhausted:
                    return i, self.clients[i]
        raise GroqDailyQuotaExceeded(f"all {len(self.clients)} Groq key(s) hit their daily limit")

    def chat(self, messages: list[dict[str, str]], *, call_role: str,
             max_tokens: int | None = None) -> dict[str, Any]:
        s = self.settings
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": s["temperature"],
            "seed": s["seed"],
            "max_completion_tokens": max_tokens or s["max_tokens"],
            "reasoning_effort": s["reasoning_effort"],
        }
        key = self.cache.key(params)
        hit = self.cache.get(key)
        if hit is not None:
            return {**hit, "call_role": call_role, "cached": True}

        last_err: Exception | None = None
        throttled_in_row = 0
        attempt = 0
        while attempt < self.max_retries:
            idx, client = self._next()
            t0 = time.perf_counter()
            try:
                resp = client.chat.completions.create(**params)
                latency = time.perf_counter() - t0
                u = resp.usage
                details = getattr(u, "completion_tokens_details", None)
                out = {
                    "text": (resp.choices[0].message.content or "").strip(),
                    "finish_reason": resp.choices[0].finish_reason,
                    "usage": {
                        "prompt": u.prompt_tokens,
                        "completion": u.completion_tokens,
                        "reasoning": getattr(details, "reasoning_tokens", None) if details else None,
                    },
                    "latency_ms": round(latency * 1000, 1),
                    "model": self.model,
                    "system_fingerprint": getattr(resp, "system_fingerprint", None),
                }
                self.cache.put(key, out)
                return {**out, "call_role": call_role, "cached": False}
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                last_err = e
                if re.search(r"per day|\(RPD\)|\(TPD\)", msg):
                    with self._lock:
                        self._exhausted.add(idx)
                    continue
                if "429" in msg or "rate_limit" in msg:
                    throttled_in_row += 1
                    if throttled_in_row < len(self.clients) - len(self._exhausted):
                        continue                      # another key may have per-minute capacity
                    throttled_in_row = 0
                elif not (isinstance(e, TRANSIENT_ERRORS) or any(x in msg for x in RETRYABLE)):
                    raise
            time.sleep(min(60.0, 3 * 2 ** attempt) * (0.75 + 0.5 * random.random()))
            attempt += 1
        raise RuntimeError(f"Groq failed after {self.max_retries} attempts: {last_err}")
