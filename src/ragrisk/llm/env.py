"""API keys and model names from .env (never hard-coded, never logged)."""
from __future__ import annotations

import os

from dotenv import load_dotenv

from ragrisk.config import PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")


def _key_list(multi_var: str, single_var: str) -> list[str]:
    keys = [k.strip() for k in os.getenv(multi_var, "").split(",") if k.strip()]
    single = os.getenv(single_var, "").strip()
    if single and single not in keys:
        keys.insert(0, single)
    return list(dict.fromkeys(keys))  # de-duplicate, keep order


def gemini_keys() -> list[str]:
    keys = _key_list("GEMINI_API_KEYS", "GEMINI_API_KEY")
    if not keys:
        raise RuntimeError("GEMINI_API_KEYS is not set in .env")
    return keys


def gemini_model() -> str:
    return os.getenv("GEMINI_MODEL", "gemini-3.5-flash")


def groq_keys() -> list[str]:
    keys = _key_list("GROQ_API_KEYS", "GROQ_API_KEY")
    if not keys:
        raise RuntimeError("GROQ_API_KEY / GROQ_API_KEYS is not set in .env")
    return keys


def groq_model() -> str:
    return os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
