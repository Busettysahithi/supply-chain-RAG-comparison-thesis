"""Experiment runner: every question x every condition, randomised order, resumable.

Each response row is appended to responses.jsonl immediately, so a crash or a
rate-limit stop loses nothing; re-running with the same run_id skips completed
(qid, pipeline) pairs.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

import numpy as np

from ragrisk.io_utils import read_jsonl
from ragrisk.rag.base import Generator
from ragrisk.rag.factory import build_pipelines
from ragrisk.rag.resources import Resources


class MockGenerator:
    """Offline stand-in for GPT-OSS used by tests and --mock dry runs: answers with the
    first sentence of the first retrieved document (cited), or the refusal sentence."""

    model = "mock"

    def chat(self, messages, *, call_role, max_tokens=None):
        from ragrisk.constants import REFUSAL

        user = messages[-1]["content"]
        if call_role == "retrieval_grade":       # grade the first listed document relevant, rest irrelevant
            ids = re.findall(r"^\[([A-Z]+-[^\]]+)\]", user, re.M)
            text = json.dumps({"grades": [{"doc_id": d, "grade": "relevant" if i == 0 else "irrelevant"}
                                          for i, d in enumerate(ids)]})
        elif call_role == "query_rewrite":
            q = user.strip()
            text = "\n".join(f"{q} (variant {i})" for i in range(1, 4))
        elif "Documents:" not in user:          # warm-up / non-RAG prompts
            text = "OK"
        elif "No documents were retrieved." in user:
            text = REFUSAL
        else:
            first = user.split("Documents:\n\n", 1)[1].split("\n\n", 1)[0]
            doc_id = first.split("]", 1)[0].lstrip("[")
            body = first.split("] ", 1)[-1]
            text = f"{body.split('. ')[0].rstrip('.')}. [{doc_id}]"
        return {"text": text, "finish_reason": "stop", "usage": {"prompt": len(user) // 4, "completion": 20,
                "reasoning": 0}, "latency_ms": 1.0, "model": "mock", "system_fingerprint": None,
                "call_role": call_role, "cached": False}


def run(cfg: dict[str, Any], golden_path: Path, out_dir: Path, generator: Generator,
        run_meta: dict[str, Any], limit: int | None = None, conditions: list[str] | None = None,
        qids: list[str] | None = None) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "responses.jsonl"
    done = set()
    if out_path.exists():
        done = {(r["qid"], r["pipeline"]) for r in read_jsonl(out_path)}

    questions = read_jsonl(golden_path)
    if qids:
        missing = set(qids) - {q["qid"] for q in questions}
        if missing:
            raise ValueError(f"unknown qids: {sorted(missing)}")
        questions = [q for q in questions if q["qid"] in set(qids)]
    if limit:
        questions = questions[:limit]
    res = Resources(cfg)
    pipelines = build_pipelines(cfg, generator, res, conditions)

    # Warm-up (excluded from timings): load models, open the API connection.
    res.dense("warm-up query", 1)
    if "rerank" in pipelines:
        res.reranker.score("warm-up", ["warm-up document"])
    generator.chat([{"role": "user", "content": "Reply with OK."}], call_role="warmup", max_tokens=16)

    rng = np.random.default_rng(cfg["seed"])
    q_order = rng.permutation(len(questions))
    names = list(pipelines)
    total = len(questions) * len(names)
    n_done = len(done)
    with open(out_path, "a", encoding="utf-8", newline="\n") as f:
        for qi, q_idx in enumerate(q_order):
            q = questions[q_idx]
            for p_idx in rng.permutation(len(names)):   # drawn even when skipped: order stays reproducible
                name = names[p_idx]
                if (q["qid"], name) in done:
                    continue
                t0 = time.perf_counter()
                row = pipelines[name].answer(q["question"])
                row.update({"run_id": run_meta["run_id"], "config_hash": run_meta["config_hash"],
                            "qid": q["qid"], "type": q["type"], "answerable": q["answerable"],
                            "question_order": int(qi), "wall_ms": round((time.perf_counter() - t0) * 1000, 1)})
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                n_done += 1
                print(f"[{n_done}/{total}] {q['qid']} {name:<10} refused={row['refused']} "
                      f"total_ms={row['timing_ms']['total']:.0f}", flush=True)
    return out_path
