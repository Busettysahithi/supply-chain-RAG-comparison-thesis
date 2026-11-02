"""Scores a run: deterministic metrics + non-LLM RAGAS / NLI metrics -> one wide row per (qid, pipeline).

No LLM is used as a judge. Which metric applies where:
  * context precision / recall (RAGAS ID-based and text-based), faithfulness, numeric grounding:
    answerable questions, RAG conditions (premises = retrieved chunks).
  * evidence-grounded faithfulness, answer relevancy, answer-vs-reference similarity:
    answerable questions, all conditions incl. the baseline.
  * Refusal / decision outcomes: all questions, all conditions.
A refused answer contains no claims, so its faithfulness is defined as 1.0 (no
unsupported claim) and it is never "hallucinated"; it scores 0 on correctness.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from ragrisk.index.embed import get_embedder
from ragrisk.kb.verify import NUM_RE

from .custom_metrics import answer_correctness, citation_metrics, cosine, numerical_accuracy, retrieval_metrics


def custom_scores(responses: list[dict], golden: dict[str, dict], docs: dict[str, dict], cfg: dict,
                  strip_names: list[str]) -> pd.DataFrame:
    emb = get_embedder(cfg["embedding"]["model"])
    beta, thr = cfg["metrics"]["correctness_beta"], cfg["metrics"]["correct_threshold"]
    answers = [r["answer"] for r in responses]
    refs = [golden[r["qid"]]["reference_answer"] for r in responses]
    a_vec, r_vec = emb.embed_queries(answers), emb.embed_queries(refs)
    order_ids = {float(d["metadata"]["order_id"]) for d in docs.values() if d["doc_type"] == "order"}

    rows = []
    for r, av, rv in zip(responses, a_vec, r_vec):
        g = golden[r["qid"]]
        refused = bool(r["refused"])
        row: dict[str, Any] = {"qid": r["qid"], "pipeline": r["pipeline"], "type": g["type"],
                               "answerable": g["answerable"], "refused": refused}
        if g["answerable"]:
            sim = cosine(av, rv)
            row["semantic_sim"] = sim
            row["answer_correctness"] = 0.0 if refused else answer_correctness(r["answer"], g["reference_answer"], sim, beta)
            ev_nums = [float(t.replace(",", "")) for d in g["evidence_doc_ids"]
                       for t in NUM_RE.findall(docs[d]["text"])]
            num = numerical_accuracy(r["answer"], g["reference_numbers"], g["question"], strip_names, order_ids,
                                     evidence_numbers=ev_nums)
            row.update(num)
            row.update(citation_metrics(r["answer"], r["retrieved_ids"], g["evidence_doc_ids"]))
            if r["pipeline"] != "baseline":
                row.update(retrieval_metrics(r["retrieved_ids"], g["evidence_doc_ids"]))
            numbers_ok = (num["n_reference_numbers"] == 0 and num["n_generated_numbers"] == 0) or \
                         (num["num_precision"] == 1.0)
            row["correct"] = int((not refused) and row["answer_correctness"] >= thr and numbers_ok)
            row["false_refusal"] = int(refused)
            row["decision_correct"] = int(not refused)
        else:
            row["correct_refusal"] = int(refused)
            row["correct"] = int(refused)
            row["decision_correct"] = int(refused)
        t = r["timing_ms"]
        tk = r["tokens"]
        row.update({f"latency_{k}_ms": v for k, v in t.items()})
        row.update({f"tokens_{k}": v for k, v in tk.items()})
        row["tokens_total"] = sum(v for v in tk.values() if v)
        row["cached"] = r.get("cached", False)
        rows.append(row)
    return pd.DataFrame(rows)


def merge_eval(scores: pd.DataFrame, judged: pd.DataFrame) -> pd.DataFrame:
    """Join deterministic scores with the non-LLM RAGAS / NLI scores and apply refusal rules."""
    df = scores.merge(judged, on=["qid", "pipeline"], how="left") if len(judged) else scores.copy()
    for col in ["faithfulness", "grounded_faithfulness", "answer_relevancy", "context_precision", "context_recall"]:
        df[col] = pd.to_numeric(df[col], errors="coerce") if col in df else np.nan
    ans = df["answerable"].astype(bool)
    ref = df["refused"].astype(bool)
    is_baseline = df["pipeline"].eq("baseline")
    # Refusals contain no claims: faithful by definition, never hallucinated.
    df.loc[ans & ref & ~is_baseline, "faithfulness"] = 1.0
    df.loc[ans & ref, "grounded_faithfulness"] = 1.0
    # The baseline has no retrieved context, so retrieved-context faithfulness is undefined.
    df.loc[is_baseline, "faithfulness"] = np.nan
    df["hallucination_rate"] = 1.0 - df["faithfulness"]
    df["hallucinated"] = np.where(ans & df["grounded_faithfulness"].notna(),
                                  (df["grounded_faithfulness"] < 1.0).astype(float), np.nan)
    return df
