"""Gemini as a STAND-IN answer generator (same interface as GroqClient.chat).

For pipeline testing only while no GROQ_API_KEY is available. The thesis
experiment uses GPT-OSS 120B on Groq; results produced with this generator are
labelled generator="gemini-standin" and are never mixed with experiment results.
"""
from __future__ import annotations

from typing import Any

from .gemini import GeminiClient


class GeminiStandInGenerator:
    def __init__(self, temperature: float = 0.0, model: str | None = None):
        self.client = GeminiClient(model=model)
        self.model = f"{self.client.model} (stand-in)"
        self.temperature = temperature

    def chat(self, messages: list[dict[str, str]], *, call_role: str,
             max_tokens: int | None = None) -> dict[str, Any]:
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system") or None
        prompt = "\n\n".join(m["content"] for m in messages if m["role"] != "system")
        r = self.client.generate(prompt, system=system, temperature=self.temperature, tag=f"standin:{call_role}")
        return {
            "text": r["text"].strip(),
            "finish_reason": "stop",
            "usage": {"prompt": r["usage"]["prompt"], "completion": r["usage"]["completion"],
                      "reasoning": r["usage"].get("thinking")},
            "latency_ms": round(r["latency_s"] * 1000, 1),
            "model": self.model,
            "system_fingerprint": None,
            "call_role": call_role,
            "cached": r["cached"],
        }
