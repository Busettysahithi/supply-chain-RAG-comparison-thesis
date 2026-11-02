"""Builds the experimental conditions (Exp 1-7) over one shared set of resources and generator."""
from __future__ import annotations

from typing import Any

from .base import Generator, Pipeline
from .baseline import NoRetrievalBaseline
from .crag import CorrectiveRAG
from .hybrid import HybridRAG
from .hybrid_rerank import HybridRerankRAG
from .multiquery import MultiQueryRAG
from .naive import NaiveRAG
from .rerank import RerankRAG
from .resources import Resources

PIPELINES = {p.name: p for p in (NaiveRAG, HybridRAG, MultiQueryRAG, RerankRAG, NoRetrievalBaseline,
                                    CorrectiveRAG, HybridRerankRAG)}


def build_pipelines(cfg: dict[str, Any], generator: Generator, res: Resources | None = None,
                    names: list[str] | None = None) -> dict[str, Pipeline]:
    res = res or Resources(cfg)
    names = names or cfg["metrics"]["conditions"]
    return {n: PIPELINES[n](res, generator, cfg) for n in names}
