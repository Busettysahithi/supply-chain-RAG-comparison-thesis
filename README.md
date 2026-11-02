# RAGAS-Based Statistical Evaluation of Hallucination-Aware Retrieval-Augmented Generative AI for Explainable Supply Chain Delivery Risk Analysis

This repository contains the implementation and experiment snapshot for evidence-based supply-chain delivery-risk analysis using the DataCo Supply Chain dataset.

## Repository contents

- `src/` — reusable Python modules for data preparation, knowledge-base creation, indexing, LLM access, RAG architectures, evaluation and statistical analysis.
- `scripts/` — numbered end-to-end workflow scripts.
- `configs/` — frozen experiment configuration and prompt templates.
- `experiments/` — experiment entry points and instructions.
- `data/` — prepared data, golden questions, knowledge-base documents, vector-store files and local model-response/NLI caches.
- `results/` — experiment runs, per-question responses and traces, evaluation scores, audits, statistical summaries and figures.
- `docs/` — workflow, experimental design, implementation plan and report assets.
- `tests/` — automated tests.
- `Dataco Dataset/` — source DataCo dataset files included in this private research snapshot.

This snapshot preserves the files from the supplied project archive. Generated caches and outputs may be large and can be reproducible from the scripts.

## Experimental conditions

The implementation compares six RAG architectures—Naïve RAG, Hybrid RAG, Multi-query RAG, Reranking-based RAG, Corrective RAG (CRAG), and Hybrid + Reranking—plus a separate no-retrieval LLM baseline. The baseline is not a RAG architecture.

See `docs/END_TO_END_FLOW.md`, `docs/EXPERIMENTAL_DESIGN.md` and `experiments/exp1_main_comparison/README.md` for workflow and experiment details.

## Credentials

The real `.env` file is deliberately not included because it contains API credentials. Copy `.env.example` to `.env` and provide your own credentials locally. Never commit API keys, passwords or tokens. This repository is private, but credentials should still remain outside version control.

## Environment setup

Create and activate a Python virtual environment, then install the dependencies:

```bash
python -m venv .venv
# Activate the virtual environment, then run:
python -m pip install --upgrade pip
python -m pip install -r requirements.lock.txt
```

## Research scope

The explanations are intended to be descriptive and evidence-based: they should be supported by retrieved supply-chain records rather than presented as causal claims.
