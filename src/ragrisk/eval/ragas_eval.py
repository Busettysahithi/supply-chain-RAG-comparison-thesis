"""Non-LLM evaluation: RAGAS 0.4.3 non-LLM metrics + NLI/number-based faithfulness.

No LLM is used as a judge anywhere in evaluation (design decision). The metrics are:

RAGAS non-LLM metrics
  context_precision        IDBasedContextPrecision   retrieved doc IDs vs golden evidence IDs
  context_recall           IDBasedContextRecall      retrieved doc IDs vs golden evidence IDs
  context_precision_text   NonLLMContextPrecisionWithReference  string similarity to evidence text
  context_recall_text      NonLLMContextRecall                  string similarity to evidence text
  semantic_similarity      SemanticSimilarity        answer vs reference, sentence embeddings
  rouge_l                  RougeScore (rougeL, F1)   answer vs reference
  bleu                     BleuScore                 answer vs reference
  string_similarity        NonLLMStringSimilarity    answer vs reference (Levenshtein)

Faithfulness (RAGAS has no non-LLM faithfulness; FaithfulnesswithHHEM still needs an LLM
for claim extraction), computed with a fine-tuned NLI classifier plus a deterministic number check:
  an answer sentence is SUPPORTED iff NLI entailment >= threshold against at least one premise
  document AND every number in the sentence occurs in that document.
  faithfulness            premises = retrieved documents       (RAG conditions)
  grounded_faithfulness   premises = golden evidence documents (all conditions, incl. baseline)
  numeric_grounding       share of answer numbers found in the retrieved documents
Answer relevancy: cosine similarity of question and answer embeddings (0 for refusals).
"""
from __future__ import annotations

import asyncio
import math
import os
import re
from typing import Any

# RAGAS sends usage telemetry over the network on every metric/embedding call and waits for it,
# which slowed scoring ~10x and leaks run metadata. Disable before ragas is imported.
os.environ.setdefault("RAGAS_DO_NOT_TRACK", "true")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from ragas import EvaluationDataset, RunConfig, evaluate  # noqa: E402
from ragas.dataset_schema import SingleTurnSample  # noqa: E402
from ragas.embeddings.base import BaseRagasEmbeddings  # noqa: E402
from ragas.metrics import (BleuScore, IDBasedContextPrecision, IDBasedContextRecall,  # noqa: E402
                           NonLLMContextPrecisionWithReference, NonLLMContextRecall, NonLLMStringSimilarity,
                           RougeScore, SemanticSimilarity)

from ragrisk.config import PROJECT_ROOT  # noqa: E402
from ragrisk.index.embed import Embedder  # noqa: E402
from ragrisk.kb.verify import NUM_RE  # noqa: E402
from ragrisk.llm.cache import DiskCache  # noqa: E402

from .refusal import CITATION_RE, normalize_citations  # noqa: E402

SENT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


class SentenceTransformerRagasEmbeddings(BaseRagasEmbeddings):
    """RAGAS embeddings backed by the frozen local sentence-transformer (query-style, symmetric)."""

    def __init__(self, embedder: Embedder):
        super().__init__()
        self.embedder = embedder

    def embed_query(self, text: str) -> list[float]:
        return self.embedder.embed_queries([text])[0].tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.embedder.embed_queries(texts).tolist()

    async def aembed_query(self, text: str) -> list[float]:
        return await asyncio.to_thread(self.embed_query, text)

    async def aembed_documents(self, texts: list[str]) -> list[list[float]]:
        return await asyncio.to_thread(self.embed_documents, texts)


# ---------------------------------------------------------------- sentence-level faithfulness

CLAUSE_RE = re.compile(r",\s*(?:while|whereas|but)\s+|;\s+|\s+whereas\s+", re.I)


LIST_ITEM_RE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+(.*\S)\s*$")


def _segments(text: str) -> list[str]:
    """Prose segments; markdown list items become their own segment joined to the lead-in line
    ('Top products are:' + '- A (313 items)' -> 'Top products are A (313 items)')."""
    segs, lead, buf = [], None, []
    for line in text.splitlines():
        m = LIST_ITEM_RE.match(line)
        if m:
            if buf:
                segs.append(" ".join(buf))
                buf = []
            segs.append(f"{lead.rstrip(':').strip()} {m.group(1)}" if lead else m.group(1))
        elif line.strip():
            if line.strip().endswith(":"):
                lead = line.strip()
            else:
                lead = None
                buf.append(line.strip())
    if buf:
        segs.append(" ".join(buf))
    return segs


def answer_sentences(answer: str) -> list[str]:
    """Atomic claims: sentences and list items, with compound sentences split at clear clause
    boundaries (', while' / ', whereas' / ', but' / ';'). Plain 'and' is not split: it would create
    subject-less fragments such as 'a profit of 20.80'."""
    text = CITATION_RE.sub(" ", normalize_citations(answer))
    text = re.sub(r"\*\*|__", "", text)                       # markdown emphasis
    claims = []
    for seg in _segments(text):
        seg = re.sub(r"\s+", " ", seg).strip()
        for s in SENT_RE.split(seg):
            for c in CLAUSE_RE.split(s):
                c = c.strip(" ,.;")
                if re.search(r"[A-Za-z]", c) and len(c.split()) >= 3:
                    claims.append(c + ".")
    return claims


def doc_entity(title: str) -> str:
    """Entity a document is about, from its title sentence:
    '[YEAR-2017] Yearly summary: 2017.' -> '2017'; '[ORD-5843] Order-level record: order 5843.' -> '5843'."""
    label = title.split(":", 1)[-1].strip().rstrip(".")
    return label.removeprefix("order ").strip()


def names_entity(claim: str, entity: str) -> bool:
    # Not inside a longer token or number ('2017.5'), but a trailing full stop is fine ('Central America.').
    return re.search(rf"(?<![\w.]){re.escape(entity)}(?!\w|\.\d)", claim, re.I) is not None


COMPARE_SPLIT_RE = re.compile(r"\s+to\s+(?=[\d+-])|\s*,?\s+compared (?:with|to)\s+|\s+versus\s+|\s+vs\.?\s+|"
                              r",?\s+while\s+|,?\s+whereas\s+|,?\s+against\s+|,?\s+and\s+(?=\S*\s*\S*\s*[\d+-])", re.I)
DOWN_RE = re.compile(r"\b(fell|fall|falls|dropped|drop|declined|decline|decreased|decrease|lower|lowest|less|"
                     r"shrank|down)\b", re.I)
UP_RE = re.compile(r"\b(rose|rise|rises|increased|increase|grew|grow|higher|highest|more|climbed|up)\b", re.I)


def entities_in_order(claim: str, entities: list[str]) -> list[str]:
    """Entities named in the claim, in the order they first appear."""
    found = [(m.start(), e) for e in entities
             for m in [re.search(rf"(?<![\w.]){re.escape(e)}(?!\w|\.\d)", claim, re.I)] if m]
    return [e for _, e in sorted(found)]


def comparative_supported(claim: str, docs: list[str], entities: list[str], strip_names: list[str],
                          inherited: list[str] | None = None) -> bool:
    """Deterministic check of a numeric claim comparing >= 2 entities (NLI cannot reason about
    'fell from A in 2017 to B in 2018'). The claim is split at comparison connectors; every number
    must occur in the document of the entity named in its own segment (blocks value swaps), and a
    direction word (fell/rose, lower/higher) must agree with the order of the two numbers.

    Pronoun-aware: a claim that names fewer than two entities ('Total profit dropped from A to B over
    the same comparison') may use `inherited` - the ordered entities of the most recent earlier claim
    in the same answer that named >= 2. Its numeric segments are then bound to those entities in
    order (first number -> first entity, ...); the segment count must match exactly."""
    named = [(e, d) for e, d in zip(entities, docs) if names_entity(claim, e)]
    segments = [s for s in COMPARE_SPLIT_RE.split(claim) if s and s.strip()]
    if len(segments) < 2:
        return False
    if len(named) < 2:
        if not inherited or len(inherited) < 2:
            return False
        doc_of = dict(zip(entities, docs))
        numeric = [seg for seg in segments if _numbers(seg, strip_names)]
        if len(numeric) != len(inherited) or any(len(_numbers(seg, strip_names)) != 1 for seg in numeric):
            return False
        bound = []
        for seg, ent in zip(numeric, inherited):
            v = _numbers(seg, strip_names)[0]
            doc_nums = np.abs(np.array(_numbers(doc_of[ent], strip_names) or [np.nan]))
            if not np.any(np.isclose(doc_nums, abs(v), atol=0.005, rtol=0)):
                return False
            bound.append(v)
        return _direction_ok(claim, bound)
    first_entity = next((e for e, _ in sorted(named, key=lambda x: claim.lower().find(x[0].lower()))), None)
    bound: list[float] = []
    for seg in segments:
        nums = _numbers(seg, strip_names)
        if not nums:
            continue
        ents = [(e, d) for e, d in named if names_entity(seg, e)]
        if len(ents) != 1:
            # the leading segment may carry its number before the entity is repeated, e.g.
            # '2017 net sales were A and 2018 ...' is covered above; anything ambiguous is not verified
            if len(ents) == 0 and not bound and first_entity:
                ents = [(e, d) for e, d in named if e == first_entity]
            else:
                return False
        doc_nums = np.abs(np.array(_numbers(ents[0][1], strip_names) or [np.nan]))
        for v in nums:
            if not np.any(np.isclose(doc_nums, abs(v), atol=0.005, rtol=0)):
                return False
        bound.append(nums[0])
    return len(bound) >= 2 and _direction_ok(claim, bound)


def _direction_ok(claim: str, bound: list[float]) -> bool:
    """A direction word must agree with the order of exactly two compared numbers."""
    if len(bound) == 2:
        a, b = bound
        if DOWN_RE.search(claim) and not UP_RE.search(claim) and not a > b:
            return False
        if UP_RE.search(claim) and not DOWN_RE.search(claim) and not a < b:
            return False
    return True


def _numbers(text: str, strip_names: list[str]) -> list[float]:
    for n in strip_names:
        text = text.replace(n, " ")
    return [float(t.replace(",", "")) for t in NUM_RE.findall(text)]


def numbers_supported(sentence: str, premise: str, strip_names: list[str]) -> bool:
    """Every number in the sentence occurs in the premise (sign-insensitive, printed precision)."""
    prem = np.array(_numbers(premise, strip_names) or [np.nan])
    for v in _numbers(sentence, strip_names):
        if not np.any(np.isclose(np.abs(prem), abs(v), atol=0.005, rtol=0)):
            return False
    return True


DOC_SENT_RE = re.compile(r"(?<=\.)\s+(?=[A-Z\[])")


def doc_sentences(doc: str) -> tuple[str, list[str]]:
    """(title sentence, remaining sentences). The title ('[ORD-5843] Order-level record: order 5843.')
    is kept with every premise so the NLI model knows which entity the evidence is about."""
    parts = [p.strip() for p in DOC_SENT_RE.split(doc.strip()) if p.strip()]
    return parts[0], parts[1:]


class NLIFaithfulness:
    """Sentence-level NLI faithfulness with evidence-sentence selection (no LLM).

    Long multi-fact documents make NLI models predict spurious contradictions, so for every answer
    sentence the premise is built from the title plus the `top_m` most similar sentences (local
    sentence embeddings) of each document, plus one cross-document premise for answers that combine
    facts from several documents. A sentence is supported iff, for some premise, entailment >=
    threshold AND every number in the sentence occurs in that premise.
    """

    def __init__(self, model_name: str, threshold: float, strip_names: list[str], embedder: Embedder,
                 top_m: int = 3, cross_m: int = 4):
        from sentence_transformers import CrossEncoder

        self.model = CrossEncoder(model_name, device="cpu")
        self.model_name = model_name
        labels = {v.lower(): k for k, v in self.model.model.config.id2label.items()}
        self.entail_idx = labels["entailment"]
        self.threshold = threshold
        self.strip_names = strip_names
        self.embedder = embedder
        self.top_m, self.cross_m = top_m, cross_m
        self._emb_cache: dict[str, np.ndarray] = {}
        self.cache = DiskCache(PROJECT_ROOT / "data" / "cache" / "nli")

    def _emb(self, texts: list[str]) -> np.ndarray:
        missing = [t for t in dict.fromkeys(texts) if t not in self._emb_cache]
        if missing:
            for t, v in zip(missing, self.embedder.embed_queries(missing)):
                self._emb_cache[t] = v
        return np.array([self._emb_cache[t] for t in texts])

    def premises_for(self, sentence: str, docs: list[str]) -> tuple[list[str], str | None]:
        """(per-document premises, cross-document premise or None)."""
        s_vec = self._emb([sentence])[0]
        per_doc, pool = [], []
        for d in docs:
            title, sents = doc_sentences(d)
            if not sents:
                per_doc.append(title)
                continue
            sims = self._emb(sents) @ s_vec
            ranked = list(np.argsort(-sims)[: self.top_m])
            # Short premises: NLI accuracy drops sharply when unrelated sentences are added, so each of
            # the top-m sentences is a premise on its own (with the title), plus the top-2 jointly for
            # claims that span two adjacent facts.
            per_doc += [f"{title} {sents[i]}" for i in ranked]
            if len(ranked) > 1:
                per_doc.append(" ".join([title] + [sents[i] for i in sorted(ranked[:2])]))
            pool += [(float(sims[i]), title, sents[i]) for i in range(len(sents))]
        cross = None
        if len(docs) > 1 and pool:
            # Cross-document premise: each selected sentence stays attached to its own document title,
            # otherwise "The late-delivery rate of 55.8% ..." loses which entity it belongs to.
            best = sorted(pool, key=lambda x: -x[0])[: self.cross_m]
            grouped: dict[str, list[str]] = {}
            for _, t, s in best:
                grouped.setdefault(t, []).append(s)
            cross = " ".join(f"{t} {' '.join(ss)}" for t, ss in grouped.items())
        return per_doc, cross

    def entailment(self, pairs: list[tuple[str, str]]) -> list[float]:
        out: list[float | None] = []
        todo = []
        for i, (p, h) in enumerate(pairs):
            hit = self.cache.get(self.cache.key({"m": self.model_name, "p": p, "h": h}))
            out.append(None if hit is None else hit["e"])
            if hit is None:
                todo.append(i)
        if todo:
            probs = self.model.predict([pairs[i] for i in todo], apply_softmax=True, batch_size=16,
                                       show_progress_bar=False)
            for i, row in zip(todo, probs):
                e = float(row[self.entail_idx])
                out[i] = e
                p, h = pairs[i]
                self.cache.put(self.cache.key({"m": self.model_name, "p": p, "h": h}), {"e": e})
        return [float(x) for x in out]

    def score(self, answer: str, docs: list[str]) -> dict[str, Any]:
        verdicts = self.claim_verdicts(answer, docs)
        if not verdicts or not docs:
            return {"score": None, "n_claims": len(verdicts), "n_supported": 0}
        supported = sum(v["supported"] for v in verdicts)
        return {"score": supported / len(verdicts), "n_claims": len(verdicts), "n_supported": supported}

    def claim_verdicts(self, answer: str, docs: list[str]) -> list[dict[str, Any]]:
        """Per-claim verdicts: claim, supported, route ('nli' | 'comparative' | None), best entailment."""
        sents = answer_sentences(answer)
        if not sents or not docs:
            return [{"claim": c, "supported": False, "route": None, "best_entailment": None} for c in sents]
        entities = [doc_entity(doc_sentences(d)[0]) for d in docs]
        claim_premises = []
        for s in sents:
            per_doc, cross = self.premises_for(s, docs)
            if not _numbers(s, self.strip_names):
                claim_premises.append(per_doc + ([cross] if cross else []))
                continue
            # Numeric claims: a free cross-document premise lets a number from another entity's
            # document (e.g. a dataset-wide rate) be mis-bound, so a numeric claim may only combine
            # documents whose entities it NAMES (e.g. '... 10.6M in 2017 to 0.3M in 2018'), and the
            # combined premise contains only those documents.
            named = [d for d, ent in zip(docs, entities) if names_entity(s, ent)]
            extra = []
            if len(named) >= 2:
                parts = []
                for d in named:
                    title, ds = doc_sentences(d)
                    if ds:
                        sims = self._emb(ds) @ self._emb([s])[0]
                        top = sorted(np.argsort(-sims)[: self.cross_m // 2 or 1])
                        parts.append(" ".join([title] + [ds[i] for i in top]))
                extra = [" ".join(parts)]
            claim_premises.append(per_doc + extra)
        # Two-stage evaluation (identical result, far fewer NLI calls): a claim is supported iff ANY of its
        # premises supports it, so first test each claim's most similar premise; only claims still
        # unresolved are tested against the remaining premises. Each stage is one batched NLI call.
        def ok(e: float, p: str, s: str) -> bool:
            return e >= self.threshold and numbers_supported(s, p, self.strip_names)

        best_first = [sorted(ps, key=lambda p: -float(self._emb([p])[0] @ self._emb([s])[0])) for s, ps in
                      zip(sents, claim_premises)]
        stage1 = self.entailment([(ps[0], s) for s, ps in zip(sents, best_first)])
        resolved = [ok(e, ps[0], s) for e, s, ps in zip(stage1, sents, best_first)]
        best_e = list(stage1)
        todo = [(i, p) for i, (s, ps) in enumerate(zip(sents, best_first)) if not resolved[i] for p in ps[1:]]
        if todo:
            for (i, p), e in zip(todo, self.entailment([(p, sents[i]) for i, p in todo])):
                resolved[i] = resolved[i] or ok(e, p, sents[i])
                best_e[i] = max(best_e[i], e)
        route = ["nli" if r else None for r in resolved]
        # Comparative numeric claims across entities: deterministic verifier as a second route, with the
        # entities of the most recent multi-entity claim carried forward for claims that refer back
        # to it ('... over the same comparison').
        antecedent: list[str] | None = None
        for i, s in enumerate(sents):
            if not resolved[i] and _numbers(s, self.strip_names):
                resolved[i] = comparative_supported(s, docs, entities, self.strip_names, inherited=antecedent)
                route[i] = "comparative" if resolved[i] else None
            named = entities_in_order(s, entities)
            if len(named) >= 2:
                antecedent = named
        return [{"claim": c, "supported": bool(r), "route": rt, "best_entailment": round(float(e), 4)}
                for c, r, rt, e in zip(sents, resolved, route, best_e)]


def numeric_grounding(answer: str, premises: list[str], strip_names: list[str]) -> float | None:
    text = CITATION_RE.sub(" ", normalize_citations(answer))
    nums = _numbers(text, strip_names)
    if not nums or not premises:
        return None
    prem = np.abs(np.array([v for p in premises for v in _numbers(p, strip_names)] or [np.nan]))
    return float(np.mean([np.any(np.isclose(prem, abs(v), atol=0.005, rtol=0)) for v in nums]))


# ---------------------------------------------------------------- evaluator

RAGAS_COLUMNS = {
    "context_precision": "id_based_context_precision",
    "context_recall": "id_based_context_recall",
    "context_precision_text": "non_llm_context_precision_with_reference",
    "context_recall_text": "non_llm_context_recall",
    "semantic_similarity": "semantic_similarity",
    "rouge_l": "rouge_score(mode=fmeasure)",
    "bleu": "bleu_score",
    "string_similarity": "non_llm_string_similarity",
}


class NonLLMEvaluator:
    def __init__(self, eval_cfg: dict[str, Any], embedder: Embedder, strip_names: list[str]):
        self.cfg = eval_cfg
        self.embedder = embedder
        self.emb = SentenceTransformerRagasEmbeddings(embedder)
        self.nli = NLIFaithfulness(eval_cfg["nli_model"], eval_cfg["entailment_threshold"], strip_names, embedder,
                                   top_m=eval_cfg["evidence_sentences_per_doc"],
                                   cross_m=eval_cfg["evidence_sentences_cross_doc"])
        self.strip_names = strip_names
        self.run_config = RunConfig(max_workers=4, timeout=600)

    def _ragas(self, samples: list[SingleTurnSample], metrics: list) -> pd.DataFrame:
        if not samples:
            return pd.DataFrame()
        res = evaluate(EvaluationDataset(samples=samples), metrics=metrics, embeddings=self.emb,
                       run_config=self.run_config, raise_exceptions=False, show_progress=False)
        return res.to_pandas()

    def score(self, responses: list[dict], golden: dict[str, dict], docs: dict[str, dict],
              rag_conditions: list[str]) -> tuple[pd.DataFrame, dict[str, Any]]:
        rows = [r for r in responses if golden[r["qid"]]["answerable"]]
        if not rows:
            return pd.DataFrame(columns=["qid", "pipeline"]), {"rows": 0}
        rag_rows = [r for r in rows if r["pipeline"] in rag_conditions]

        def ev_texts(r):
            return [docs[d]["text"] for d in golden[r["qid"]]["evidence_doc_ids"]]

        # RAGAS answer-vs-reference metrics: every answerable row, every condition
        ans = self._ragas([SingleTurnSample(user_input=golden[r["qid"]]["question"], response=r["answer"],
                                            reference=golden[r["qid"]]["reference_answer"]) for r in rows],
                          [SemanticSimilarity(), RougeScore(rouge_type="rougeL", mode="fmeasure"), BleuScore(),
                           NonLLMStringSimilarity()])
        # RAGAS context metrics: RAG conditions only (the baseline retrieves nothing)
        ctx = self._ragas([SingleTurnSample(
            user_input=golden[r["qid"]]["question"], response=r["answer"],
            reference=golden[r["qid"]]["reference_answer"],
            retrieved_contexts=[c["text"] for c in r["retrieved"]] or [""], reference_contexts=ev_texts(r),
            retrieved_context_ids=r["retrieved_ids"] or ["<none>"],
            reference_context_ids=golden[r["qid"]]["evidence_doc_ids"]) for r in rag_rows],
            [IDBasedContextPrecision(), IDBasedContextRecall(), NonLLMContextPrecisionWithReference(),
             NonLLMContextRecall()])

        q_vec = self.embedder.embed_queries([golden[r["qid"]]["question"] for r in rows])
        a_vec = self.embedder.embed_queries([r["answer"] for r in rows])
        out = []
        for i, r in enumerate(rows):
            rec: dict[str, Any] = {"qid": r["qid"], "pipeline": r["pipeline"]}
            for name in ("semantic_similarity", "rouge_l", "bleu", "string_similarity"):
                rec[name] = _num(ans.iloc[i][RAGAS_COLUMNS[name]])
            refused = bool(r["refused"])
            rec["answer_relevancy"] = 0.0 if refused else float(
                np.dot(q_vec[i], a_vec[i]) / (np.linalg.norm(q_vec[i]) * np.linalg.norm(a_vec[i])))
            g = self.nli.score(r["answer"], ev_texts(r)) if not refused else {"score": None, "n_claims": 0,
                                                                                "n_supported": 0}
            rec["grounded_faithfulness"] = g["score"]
            rec["grounded_n_claims"], rec["grounded_n_supported"] = g["n_claims"], g["n_supported"]
            if r["pipeline"] in rag_conditions and not refused:
                prem = [c["text"] for c in r["retrieved"]]
                f = self.nli.score(r["answer"], prem)
                rec["faithfulness"], rec["n_claims"], rec["n_supported"] = f["score"], f["n_claims"], f["n_supported"]
                rec["numeric_grounding"] = numeric_grounding(r["answer"], prem, self.strip_names)
            out.append(rec)
        df = pd.DataFrame(out)
        if len(ctx):
            keys = pd.DataFrame([{"qid": r["qid"], "pipeline": r["pipeline"]} for r in rag_rows])
            for name in ("context_precision", "context_recall", "context_precision_text", "context_recall_text"):
                keys[name] = [_num(v) for v in ctx[RAGAS_COLUMNS[name]]]
            df = df.merge(keys, on=["qid", "pipeline"], how="left")
        metric_cols = [c for c in df.columns if c not in ("qid", "pipeline")]
        status = {"evaluator": "non-LLM (RAGAS non-LLM metrics + NLI/number faithfulness)",
                  "nli_model": self.nli.model_name, "entailment_threshold": self.nli.threshold,
                  "rows": len(rows), "failed_cells": {c: int(df[c].isna().sum()) for c in metric_cols}}
        return df, status


def _num(v) -> float | None:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v
