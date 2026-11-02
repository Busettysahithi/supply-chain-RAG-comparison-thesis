"""Gemini client: key rotation, retry with exponential backoff, disk cache, usage capture."""
from __future__ import annotations

import itertools
import json
import random
import threading
import time
from typing import Any

from google import genai
from google.genai import types

from ragrisk.config import PROJECT_ROOT

from .cache import DiskCache
from .env import gemini_keys, gemini_model

RETRYABLE = ("429", "500", "502", "503", "504", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "DEADLINE", "timed out")


class DailyQuotaExceeded(RuntimeError):
    """Every key hit its per-day quota; retrying today is pointless."""


class GeminiClient:
    def __init__(self, model: str | None = None, cache_dir: str = "data/cache/gemini",
                 max_retries: int = 10, thinking_level: str | None = None):
        self.model = model or gemini_model()
        self.clients = [genai.Client(api_key=k) for k in gemini_keys()]
        self._cycle = itertools.cycle(range(len(self.clients)))
        self._lock = threading.Lock()
        self.cache = DiskCache(PROJECT_ROOT / cache_dir)
        self.max_retries = max_retries
        self.thinking_level = thinking_level
        self._exhausted: set[int] = set()   # keys that hit their daily quota; skipped for the rest of the run

    def _next_client(self) -> tuple[int, genai.Client]:
        with self._lock:
            for _ in range(len(self.clients)):
                i = next(self._cycle)
                if i not in self._exhausted:
                    return i, self.clients[i]
        raise DailyQuotaExceeded(f"all {len(self.clients)} key(s) hit the daily quota for {self.model}")

    def _mark_exhausted(self, i: int) -> None:
        with self._lock:
            self._exhausted.add(i)

    def generate(self, prompt: str, *, system: str | None = None, temperature: float = 0.0,
                 json_schema: dict[str, Any] | None = None, tag: str = "") -> dict[str, Any]:
        """Returns {"text", "json" (if schema), "usage", "latency_s", "cached"}."""
        payload = {"model": self.model, "system": system, "prompt": prompt,
                   "temperature": temperature, "schema": json_schema,
                   "thinking_level": self.thinking_level}
        key = self.cache.key(payload)
        hit = self.cache.get(key)
        if hit is not None:
            return {**hit, "cached": True}

        cfg: dict[str, Any] = {"temperature": temperature}
        if system:
            cfg["system_instruction"] = system
        if json_schema:
            cfg["response_mime_type"] = "application/json"
            cfg["response_schema"] = json_schema
        if self.thinking_level:
            cfg["thinking_config"] = types.ThinkingConfig(thinking_level=self.thinking_level)
        config = types.GenerateContentConfig(**cfg)

        last_err: Exception | None = None
        attempt = 0
        while attempt < self.max_retries:
            idx, client = self._next_client()   # raises DailyQuotaExceeded when no key is left
            t0 = time.perf_counter()
            try:
                resp = client.models.generate_content(model=self.model, contents=prompt, config=config)
                text = resp.text or ""
                u = resp.usage_metadata
                out = {
                    "text": text,
                    "json": json.loads(text) if json_schema else None,
                    "usage": {"prompt": u.prompt_token_count, "completion": u.candidates_token_count,
                              "thinking": getattr(u, "thoughts_token_count", None)},
                    "latency_s": round(time.perf_counter() - t0, 3),
                    "model": self.model,
                    "tag": tag,
                }
                self.cache.put(key, out)
                return {**out, "cached": False}
            except json.JSONDecodeError as e:
                last_err = e
            except Exception as e:  # noqa: BLE001 - SDK raises several error types
                if "PerDay" in str(e):           # daily cap: drop this key, retry immediately on another
                    self._mark_exhausted(idx)
                    last_err = e
                    continue
                if not any(s in str(e) for s in RETRYABLE):
                    raise
                last_err = e
            time.sleep(min(90.0, 4 * 2 ** attempt) * (0.75 + 0.5 * random.random()))
            attempt += 1
        raise RuntimeError(f"Gemini failed after {self.max_retries} attempts: {last_err}")
