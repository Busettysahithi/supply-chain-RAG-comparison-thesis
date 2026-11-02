"""Numeric formatting rules shared by the KB, reference answers and metrics.

Money: 2 dp with thousands separators. Rates: 1 dp percent. Days: 2 dp for
averages, integers for single orders. Keeping one rule set makes numerical
accuracy checks deterministic.
"""
from __future__ import annotations

import re

import pandas as pd


def money(x: float) -> str:
    return f"{x:,.2f}"


def pct(x: float) -> str:
    """x is a fraction (0.548 -> '54.8%')."""
    return f"{x * 100:.1f}%"


def days(x: float) -> str:
    return f"{x:.2f}"


def signed_days(x: float) -> str:
    return f"{x:+.2f}"


def count(x: int) -> str:
    return f"{x:,}"


def date(ts: pd.Timestamp) -> str:
    return f"{ts.day} {ts:%B %Y}"


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def word_count(text: str) -> int:
    return len(text.split())
