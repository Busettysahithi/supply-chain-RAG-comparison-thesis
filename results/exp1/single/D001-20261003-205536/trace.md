# Exp 1 single-question trace: D001

## Step 1 - Pre-flight checks and frozen configuration

[OK] kb_matches_manifest
[OK] golden_built_on_this_kb
[OK] index_built_on_this_kb
[OK] golden_matches_manifest
[OK] config_frozen_by_pilot
embedding=e5-base-v2  reranker=cross-encoder/ms-marco-MiniLM-L-6-v2  k=5  generator=openai/gpt-oss-120b (groq)  judge=gemini-3.5-flash  config_hash=d619ff2ec019

## Step 2 - Question, reference answer and golden evidence

qid=D001  type=direct_factual  answerable=True
QUESTION : What are the net sales and profit for order 34758?
REFERENCE: For order 34758, the order net sales for all items is 589.26 and the order profit for all items is 20.80.
EVIDENCE : ['ORD-34758']
> [ORD-34758] Order-level record: order 34758. Order 34758 was placed on 22 May 2016 by a Corporate segment customer and paid by DEBIT. Order status: ON_HOLD. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 24.60; 3 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 5% discount of 7.50, net sales 142.50 and profit -14.25; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 1% discount of 1.20, net sales 118.78 and profit 10.45. Order totals: gross sales 669.96, discounts 80.70, net sales 589.26 and profit 20.80. The order was shipped on 26 May 2016 by Standard Class to Dallas, Texas, United States (US Center region, USCA market). Scheduled shipping time was 4 days and actual shipping time was 4 days, exactly as scheduled. Delivery status: Shipping on time (late-delivery risk flag 0).

## Steps 3-4 - RAG 1 - Naive


### Step 3 - Retrieval

|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-34758 |  0.8407 | YES               |
|      2 | ORD-38238 |  0.8386 |                   |
|      3 | ORD-33962 |  0.8351 |                   |
|      4 | ORD-29455 |  0.8329 |                   |
|      5 | ORD-5843  |  0.8323 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-34758] Order-level record: order 34758. Order 34758 was placed on 22 May 2016 by a Corporate segment customer and paid by DEBIT. Order status: ON_HOLD. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 24.60; 3 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 5% discount of 7.50, net sales 142.50 and profit -14.25; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 1% discount of 1.20, net sales 118.78 and profit 10 ...[6083 chars total]

ANSWER (refused=False, finish=stop):
> Order 34758 had net sales of 589.26 and a profit of 20.80 [ORD-34758].
latency ms: retrieval=145 expansion=0 rerank=0 generation=881 total=1026
tokens: answer prompt=2018 completion=93 reasoning=57 | rewrite prompt=None completion=None

## Steps 3-4 - RAG 2 - Hybrid


### Step 3 - Retrieval

dense top-5 : ['ORD-34758', 'ORD-38238', 'ORD-33962', 'ORD-29455', 'ORD-5843']
BM25  top-5 : ['ORD-34758', 'ORD-7441', 'ORD-39584', 'ORD-13052', 'ORD-7329']
fused with RRF, score = sum 1/(60 + rank)
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-34758 |  0.0328 | YES               |
|      2 | ORD-61872 |  0.0299 |                   |
|      3 | ORD-5843  |  0.0293 |                   |
|      4 | ORD-29455 |  0.0288 |                   |
|      5 | ORD-35580 |  0.0286 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-34758] Order-level record: order 34758. Order 34758 was placed on 22 May 2016 by a Corporate segment customer and paid by DEBIT. Order status: ON_HOLD. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 24.60; 3 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 5% discount of 7.50, net sales 142.50 and profit -14.25; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 1% discount of 1.20, net sales 118.78 and profit 10 ...[6756 chars total]

ANSWER (refused=False, finish=stop):
> Order 34758 recorded net sales of 589.26 and a profit of 20.80 [ORD-34758].
latency ms: retrieval=226 expansion=0 rerank=0 generation=697 total=924
tokens: answer prompt=2236 completion=96 reasoning=60 | rewrite prompt=None completion=None

## Steps 3-4 - RAG 3 - Multi-Query


### Step 3 - Retrieval

GPT-OSS query rewrites (separate call, call_role=query_rewrite):
  1. Net sales and profit details for order 34758
  2. Retrieve the net sales amount and profit for order 34758
  3. What is the total sales and profit for order ID 34758
each query -> dense top-5; merged by max cosine score
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-34758 |  0.8498 | YES               |
|      2 | ORD-33962 |  0.8413 |                   |
|      3 | ORD-38238 |  0.8389 |                   |
|      4 | ORD-34422 |  0.8346 |                   |
|      5 | ORD-51711 |  0.8335 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-34758] Order-level record: order 34758. Order 34758 was placed on 22 May 2016 by a Corporate segment customer and paid by DEBIT. Order status: ON_HOLD. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 24.60; 3 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 5% discount of 7.50, net sales 142.50 and profit -14.25; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 1% discount of 1.20, net sales 118.78 and profit 10 ...[5357 chars total]

ANSWER (refused=False, finish=stop):
> Order 34758 recorded net sales of 589.26 and a profit of 20.80【ORD-34758】.
latency ms: retrieval=578 expansion=990 rerank=0 generation=740 total=2309
tokens: answer prompt=1785 completion=92 reasoning=56 | rewrite prompt=184 completion=187

## Steps 3-4 - RAG 4 - Reranking


### Step 3 - Retrieval

first-stage dense top-5 (of 20 candidates): ['ORD-34758', 'ORD-38238', 'ORD-33962', 'ORD-29455', 'ORD-5843']
re-scored by cross-encoder; final order below is by cross-encoder score
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-34758 |  6.5543 | YES               |
|      2 | ORD-36609 |  2.55   |                   |
|      3 | ORD-4910  |  1.4055 |                   |
|      4 | ORD-42859 |  1.3372 |                   |
|      5 | ORD-38238 |  0.9294 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-34758] Order-level record: order 34758. Order 34758 was placed on 22 May 2016 by a Corporate segment customer and paid by DEBIT. Order status: ON_HOLD. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 24.60; 3 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 5% discount of 7.50, net sales 142.50 and profit -14.25; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 1% discount of 1.20, net sales 118.78 and profit 10 ...[6040 chars total]

ANSWER (refused=False, finish=stop):
> Order 34758 recorded net sales of 589.26 and a profit of 20.80【ORD-34758】.
latency ms: retrieval=142 expansion=0 rerank=4527 generation=882 total=5557
tokens: answer prompt=2003 completion=95 reasoning=59 | rewrite prompt=None completion=None

## Steps 3-4 - Baseline - no retrieval


### Step 3 - Retrieval

(no retrieval - the model only sees 'No documents were retrieved.')

### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

No documents were retrieved.

Question: What are the net sales and profit for order 34758?

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=0 expansion=0 rerank=0 generation=627 total=627
tokens: answer prompt=280 completion=64 reasoning=38 | rewrite prompt=None completion=None

## Steps 5-6 - Deterministic metrics + RAGAS (Gemini judge)

RAGAS judge: gemini-3.5-flash  complete=False  gemini keys exhausted=10/12
NOTE: some RAGAS cells are empty (judge quota). Re-run later; cached calls are reused.

## Step 7 - Comparison across conditions

|                       |   RAG 1 - Naive |   RAG 2 - Hybrid |   RAG 3 - Multi-Query |   RAG 4 - Reranking |   Baseline - no retrieval |
|:----------------------|----------------:|-----------------:|----------------------:|--------------------:|--------------------------:|
| correct               |        1        |         1        |              1        |            1        |                       0   |
| answer_correctness    |        0.718188 |         0.71872  |              0.71975  |            0.71975  |                       0   |
| num_precision         |        1        |         1        |              1        |            1        |                     nan   |
| num_recall            |        1        |         1        |              1        |            1        |                       0   |
| citation_support      |        1        |         1        |              1        |            1        |                     nan   |
| evidence_recall       |        1        |         1        |              1        |            1        |                     nan   |
| faithfulness          |        1        |         1        |              1        |            1        |                     nan   |
| grounded_faithfulness |        1        |         1        |              1        |            1        |                       1   |
| answer_relevancy      |        0.983641 |         0.978302 |              0.978302 |            0.978302 |                     nan   |
| context_precision     |        1        |         1        |              1        |            1        |                     nan   |
| context_recall        |        1        |         1        |              1        |            1        |                     nan   |
| refused               |        0        |         0        |              0        |            0        |                       1   |
| latency_total_ms      |     1025.59     |       923.78     |           2308.91     |         5557.08     |                     626.7 |
| tokens_total          |     2168        |      2392        |           2445        |         2157        |                     382   |
