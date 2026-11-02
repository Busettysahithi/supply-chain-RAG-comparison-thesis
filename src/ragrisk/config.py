"""Loads configs/experiment.yaml (+ configs/frozen.yaml) and resolves paths against the project root.

frozen.yaml is written by scripts/05_pilot.py and overrides the pilot-selected
values (embedding model, reranker). Its presence marks the configuration as frozen.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "experiment.yaml"
FROZEN_CONFIG = PROJECT_ROOT / "configs" / "frozen.yaml"


def _merge(base: dict, override: dict) -> dict:
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def load_config(path: Path | str = DEFAULT_CONFIG, use_frozen: bool = True) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    cfg["frozen"] = False
    if use_frozen and FROZEN_CONFIG.exists():
        with open(FROZEN_CONFIG, encoding="utf-8") as f:
            _merge(cfg, yaml.safe_load(f) or {})
        cfg["frozen"] = True
    cfg["paths"] = {k: PROJECT_ROOT / v for k, v in cfg["paths"].items()}
    return cfg


def config_hash(cfg: dict[str, Any]) -> str:
    """Hash of every setting that can change experiment outputs (paths excluded)."""
    relevant = {k: v for k, v in cfg.items() if k not in ("paths",)}
    return hashlib.sha256(json.dumps(relevant, sort_keys=True, default=str).encode()).hexdigest()[:12]
