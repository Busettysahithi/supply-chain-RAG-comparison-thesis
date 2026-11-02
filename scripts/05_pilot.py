"""Stage 6: pilot on the DEV set only (never the 120 evaluation questions), then freeze config.

Retrieval-only and judge-free: each candidate is scored by evidence recall@k / MRR
against the golden evidence doc IDs of the answerable dev questions.

Selection rules (fixed in advance):
  embedding: highest mean Naïve evidence_recall@k, then MRR, then fewer dimensions (faster).
             Models that truncate KB documents are excluded.
  reranker:  highest mean Reranking evidence_recall@k (with the chosen embedding), then MRR.

Writes results/pilot/pilot_results.json and configs/frozen.yaml.
"""
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import yaml  # noqa: E402

from ragrisk.config import FROZEN_CONFIG, load_config  # noqa: E402
from ragrisk.eval.custom_metrics import retrieval_metrics  # noqa: E402
from ragrisk.eval.run_pipelines import MockGenerator  # noqa: E402
from ragrisk.io_utils import read_json, read_jsonl, write_json  # noqa: E402
from ragrisk.rag.hybrid import HybridRAG  # noqa: E402
from ragrisk.rag.naive import NaiveRAG  # noqa: E402
from ragrisk.rag.rerank import RerankRAG  # noqa: E402
from ragrisk.rag.resources import Resources  # noqa: E402


def score(pipeline, questions):
    recs, mrrs, ms = [], [], []
    for q in questions:
        t0 = time.perf_counter()
        ids = [c.doc_id for c in pipeline.retrieve(q["question"]).chunks]
        ms.append((time.perf_counter() - t0) * 1000)
        m = retrieval_metrics(ids, q["evidence_doc_ids"])
        recs.append(m["evidence_recall"])
        mrrs.append(m["evidence_mrr"])
    return {"evidence_recall": float(np.mean(recs)), "evidence_mrr": float(np.mean(mrrs)),
            "median_retrieval_ms": float(np.median(ms)), "n": len(questions)}


def main():
    cfg = load_config(use_frozen=False)
    dev = [q for q in read_jsonl(cfg["paths"]["golden_dir"] / "golden_dev.jsonl") if q["answerable"]]
    vs_manifest = read_json(cfg["paths"]["vectorstore_dir"] / "MANIFEST.json")
    gen = MockGenerator()  # retrieval only: the generator is never called

    emb_results = {}
    for key in cfg["embedding"]["candidates"]:
        info = vs_manifest["embedding_models"][key]
        res = Resources(cfg, embedding_key=key)
        emb_results[key] = {"naive": score(NaiveRAG(res, gen, cfg), dev),
                            "hybrid": score(HybridRAG(res, gen, cfg), dev),
                            "dim": info["dim"], "truncated_docs": info["truncated_docs"]}
        print(key, emb_results[key])
    eligible = {k: v for k, v in emb_results.items() if v["truncated_docs"] == 0} or emb_results
    best_emb = max(eligible, key=lambda k: (round(eligible[k]["naive"]["evidence_recall"], 6),
                                            round(eligible[k]["naive"]["evidence_mrr"], 6), -eligible[k]["dim"]))

    rr_results = {}
    for model in cfg["reranker"]["candidates"]:
        res = Resources(cfg, embedding_key=best_emb, reranker_model=model)
        rr_results[model] = score(RerankRAG(res, gen, cfg), dev)
        print(model, rr_results[model])
    best_rr = max(rr_results, key=lambda m: (round(rr_results[m]["evidence_recall"], 6),
                                             round(rr_results[m]["evidence_mrr"], 6),
                                             -rr_results[m]["median_retrieval_ms"]))

    out = cfg["paths"]["results_dir"] / "pilot"
    write_json({"created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "dev_questions": len(dev), "embedding": emb_results, "reranker": rr_results,
                "selected": {"embedding": best_emb, "reranker": best_rr}}, out / "pilot_results.json")
    frozen = {"embedding": {"model": best_emb}, "reranker": {"model": best_rr}}
    header = (f"# Written by scripts/05_pilot.py on {datetime.now(timezone.utc):%Y-%m-%d} from the dev-set pilot.\n"
              "# Do not edit by hand. Its presence marks the configuration as frozen.\n")
    FROZEN_CONFIG.write_text(header + yaml.safe_dump(frozen, sort_keys=False), encoding="utf-8")
    print(f"selected embedding={best_emb}, reranker={best_rr}; wrote {FROZEN_CONFIG}")


if __name__ == "__main__":
    main()
