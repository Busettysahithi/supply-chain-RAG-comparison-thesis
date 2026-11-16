# Exp 1 single-question trace: D017

## Step 1 - Pre-flight checks and frozen configuration

[OK] kb_matches_manifest
[OK] golden_built_on_this_kb
[OK] index_built_on_this_kb
[OK] golden_matches_manifest
[OK] config_frozen_by_pilot
embedding=e5-base-v2  reranker=cross-encoder/ms-marco-MiniLM-L-6-v2  k=5  generator=openai/gpt-oss-120b (groq)  judge=gemini-3.5-flash  config_hash=20d6c877cfed

## Step 2 - Question, reference answer and golden evidence

qid=D017  type=unanswerable  answerable=False
QUESTION : What is the shipping insurance cost for order 14790?
REFERENCE: I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
EVIDENCE : (none - the correct behaviour is to refuse)

## Steps 3-4 - Exp 1: RAG 1 - Naive


### Step 3 - Retrieval

|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-14790 |  0.8531 |                   |
|      2 | ORD-5843  |  0.8478 |                   |
|      3 | ORD-12558 |  0.8467 |                   |
|      4 | ORD-6782  |  0.8411 |                   |
|      5 | ORD-17881 |  0.8409 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-14790] Order-level record: order 14790. Order 14790 was placed on 4 August 2015 by a Home Office segment customer and paid by CASH. Order status: CLOSED. It contained 1 item: 3 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 15% discount of 27.00, net sales 152.97 and profit 38.24. The order was shipped on 6 August 2015 by First Class to Calais, Norte-Paso de Calais-Picardía, France (Western Europe region, Europe market). Scheduled shipping time was 1 days and actual shipping time was 2 days, 1 day later than scheduled. Delivery status: Late delivery (late-delivery risk flag 1).

[ORD-5843] Order-level record: order 58 ...[5471 chars total]

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=39 expansion=0 rerank=0 grading=0 generation=1023 total=1061
tokens: answer prompt=1813 completion=122 reasoning=96 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 2: RAG 2 - Hybrid


### Step 3 - Retrieval

dense top-5 : ['ORD-14790', 'ORD-5843', 'ORD-12558', 'ORD-6782', 'ORD-17881']
BM25  top-5 : ['ORD-14790', 'ORD-73123', 'ORD-67597', 'ORD-65623', 'ORD-61077']
fused with RRF, score = sum 1/(60 + rank)
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-14790 |  0.0328 |                   |
|      2 | ORD-26276 |  0.0287 |                   |
|      3 | ORD-6782  |  0.0281 |                   |
|      4 | ORD-12059 |  0.0278 |                   |
|      5 | ORD-39059 |  0.0261 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-14790] Order-level record: order 14790. Order 14790 was placed on 4 August 2015 by a Home Office segment customer and paid by CASH. Order status: CLOSED. It contained 1 item: 3 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 15% discount of 27.00, net sales 152.97 and profit 38.24. The order was shipped on 6 August 2015 by First Class to Calais, Norte-Paso de Calais-Picardía, France (Western Europe region, Europe market). Scheduled shipping time was 1 days and actual shipping time was 2 days, 1 day later than scheduled. Delivery status: Late delivery (late-delivery risk flag 1).

[ORD-26276] Order-level record: order 2 ...[4029 chars total]

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=78 expansion=0 rerank=0 grading=0 generation=1039 total=1117
tokens: answer prompt=1367 completion=108 reasoning=82 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 3: RAG 3 - Multi-Query


### Step 3 - Retrieval

GPT-OSS query rewrites (separate call, call_role=query_rewrite):
  1. What is the cost of shipping insurance for order 14790?
  2. Show the shipping insurance amount for order 14790.
  3. Retrieve the insurance cost applied to the shipping of order 14790.
each query -> dense top-5; merged by max cosine score
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-14790 |  0.8531 |                   |
|      2 | ORD-5843  |  0.8478 |                   |
|      3 | ORD-12558 |  0.8467 |                   |
|      4 | ORD-6782  |  0.8412 |                   |
|      5 | ORD-17881 |  0.8409 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-14790] Order-level record: order 14790. Order 14790 was placed on 4 August 2015 by a Home Office segment customer and paid by CASH. Order status: CLOSED. It contained 1 item: 3 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 15% discount of 27.00, net sales 152.97 and profit 38.24. The order was shipped on 6 August 2015 by First Class to Calais, Norte-Paso de Calais-Picardía, France (Western Europe region, Europe market). Scheduled shipping time was 1 days and actual shipping time was 2 days, 1 day later than scheduled. Delivery status: Late delivery (late-delivery risk flag 1).

[ORD-5843] Order-level record: order 58 ...[5471 chars total]

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=217 expansion=1010 rerank=0 grading=0 generation=1023 total=2250
tokens: answer prompt=1813 completion=122 reasoning=96 | rewrite prompt=183 completion=167 | grade prompt=None completion=None

## Steps 3-4 - Exp 4: RAG 4 - Reranking


### Step 3 - Retrieval

first-stage dense top-5 (of 20 candidates): ['ORD-14790', 'ORD-5843', 'ORD-12558', 'ORD-6782', 'ORD-17881']
re-scored by cross-encoder; final order below is by cross-encoder score
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-14790 |  5.4224 |                   |
|      2 | ORD-4910  | -4.0062 |                   |
|      3 | ORD-30973 | -4.1435 |                   |
|      4 | ORD-61872 | -4.2362 |                   |
|      5 | ORD-12558 | -4.2458 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-14790] Order-level record: order 14790. Order 14790 was placed on 4 August 2015 by a Home Office segment customer and paid by CASH. Order status: CLOSED. It contained 1 item: 3 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 15% discount of 27.00, net sales 152.97 and profit 38.24. The order was shipped on 6 August 2015 by First Class to Calais, Norte-Paso de Calais-Picardía, France (Western Europe region, Europe market). Scheduled shipping time was 1 days and actual shipping time was 2 days, 1 day later than scheduled. Delivery status: Late delivery (late-delivery risk flag 1).

[ORD-4910] Order-level record: order 49 ...[5627 chars total]

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=51 expansion=0 rerank=1529 grading=0 generation=856 total=2436
tokens: answer prompt=1871 completion=67 reasoning=41 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 5: Baseline - no retrieval


### Step 3 - Retrieval

(no retrieval - the model only sees 'No documents were retrieved.')

### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

No documents were retrieved.

Question: What is the shipping insurance cost for order 14790?

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=0 expansion=0 rerank=0 grading=0 generation=756 total=756
tokens: answer prompt=279 completion=64 reasoning=38 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 6: RAG 5 - Corrective RAG


### Step 3 - Retrieval

round 1 - dense retrieval; query: What is the shipping insurance cost for order 14790?
  retrieval evaluator (GPT-OSS, call_role=retrieval_grade, parse_ok=True):
    ORD-14790                    partial
    ORD-5843                     irrelevant
    ORD-12558                    irrelevant
    ORD-6782                     irrelevant
    ORD-17881                    irrelevant
    ORD-38238                    irrelevant
    ORD-4910                     irrelevant
    ORD-61872                    irrelevant
    ORD-12059                    irrelevant
    ORD-30973                    irrelevant
round 2 - corrective retrieval (rewritten query, hybrid); query: What is the insurance fee for shipping order 14790?
  retrieval evaluator (GPT-OSS, call_role=retrieval_grade, parse_ok=True):
    ORD-26276                    irrelevant
    ORD-39059                    irrelevant
    ORD-34758                    irrelevant
    ORD-73123                    irrelevant
    ORD-67597                    irrelevant
    ORD-65623                    irrelevant
    ORD-61077                    irrelevant
    ORD-51711                    irrelevant
    ORD-55082                    irrelevant
    ORD-59937                    irrelevant
CRAG action: AMBIGUOUS  (relevant=0, partial=1)
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-14790 |  0.8531 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-14790] Order-level record: order 14790. Order 14790 was placed on 4 August 2015 by a Home Office segment customer and paid by CASH. Order status: CLOSED. It contained 1 item: 3 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 15% discount of 27.00, net sales 152.97 and profit 38.24. The order was shipped on 6 August 2015 by First Class to Calais, Norte-Paso de Calais-Picardía, France (Western Europe region, Europe market). Scheduled shipping time was 1 days and actual shipping time was 2 days, 1 day later than scheduled. Delivery status: Late delivery (late-delivery risk flag 1).

Question: What is the shipping insuranc ...[723 chars total]

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=124 expansion=519 rerank=0 grading=2991 generation=729 total=4375
tokens: answer prompt=449 completion=131 reasoning=105 | rewrite prompt=183 completion=48 | grade prompt=5939 completion=783

## Steps 3-4 - Exp 7: RAG 6 - Hybrid + Reranking


### Step 3 - Retrieval

dense top-5 : ['ORD-14790', 'ORD-5843', 'ORD-12558', 'ORD-6782', 'ORD-17881']
BM25  top-5 : ['ORD-14790', 'ORD-73123', 'ORD-67597', 'ORD-65623', 'ORD-61077']
RRF-fused top-5 (of 20 fused candidates sent to the cross-encoder): ['ORD-14790', 'ORD-26276', 'ORD-6782', 'ORD-12059', 'ORD-39059']
re-scored by cross-encoder; final order below is by cross-encoder score
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-14790 |  5.4224 |                   |
|      2 | ORD-73123 | -3.9359 |                   |
|      3 | ORD-4910  | -4.0062 |                   |
|      4 | ORD-30973 | -4.1435 |                   |
|      5 | ORD-61872 | -4.2362 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-14790] Order-level record: order 14790. Order 14790 was placed on 4 August 2015 by a Home Office segment customer and paid by CASH. Order status: CLOSED. It contained 1 item: 3 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 15% discount of 27.00, net sales 152.97 and profit 38.24. The order was shipped on 6 August 2015 by First Class to Calais, Norte-Paso de Calais-Picardía, France (Western Europe region, Europe market). Scheduled shipping time was 1 days and actual shipping time was 2 days, 1 day later than scheduled. Delivery status: Late delivery (late-delivery risk flag 1).

[ORD-73123] Order-level record: order 7 ...[5165 chars total]

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=47 expansion=0 rerank=1474 grading=0 generation=1036 total=2562
tokens: answer prompt=1727 completion=109 reasoning=83 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 5-6 - Deterministic metrics + RAGAS (Gemini judge)

RAGAS skipped (--no-ragas)

## Step 7 - Comparison across conditions

|                  |   Exp 1 RAG 1 - Naive |   Exp 2 RAG 2 - Hybrid |   Exp 3 RAG 3 - Multi-Query |   Exp 4 RAG 4 - Reranking |   Exp 5 Baseline - no retrieval |   Exp 6 RAG 5 - Corrective RAG |   Exp 7 RAG 6 - Hybrid + Reranking |
|:-----------------|----------------------:|-----------------------:|----------------------------:|--------------------------:|--------------------------------:|-------------------------------:|-----------------------------------:|
| correct          |                  1    |                   1    |                        1    |                      1    |                             1   |                           1    |                               1    |
| refused          |                  1    |                   1    |                        1    |                      1    |                             1   |                           1    |                               1    |
| latency_total_ms |               1061.32 |                1116.82 |                     2250.16 |                   2435.93 |                           756.4 |                        4374.86 |                            2561.59 |
| tokens_total     |               2031    |                1557    |                     2499    |                   1979    |                           381   |                        8083    |                            1919    |
