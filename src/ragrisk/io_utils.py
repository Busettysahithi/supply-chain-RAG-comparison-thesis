"""Hashing, read-only artefact writing, and manifests."""
from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any

import pandas as pd

GOLDEN_DATE_COLUMNS = ["order_date", "shipping_date"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _make_writable(path: Path) -> None:
    if path.exists():
        os.chmod(path, stat.S_IREAD | stat.S_IWRITE)


def make_read_only(path: Path) -> None:
    os.chmod(path, stat.S_IREAD)


def write_csv_read_only(df: pd.DataFrame, path: Path) -> str:
    """Write CSV (UTF-8), mark read-only, return SHA-256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    _make_writable(path)
    df.to_csv(path, index=False, encoding="utf-8", date_format="%Y-%m-%d %H:%M:%S")
    make_read_only(path)
    return sha256(path)


def read_golden(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8", parse_dates=GOLDEN_DATE_COLUMNS)


def write_jsonl(records: list[dict[str, Any]], path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    _make_writable(path)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    make_read_only(path)
    return sha256(path)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_json(obj: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _make_writable(path)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, default=str)


def read_json(path: Path) -> Any:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
