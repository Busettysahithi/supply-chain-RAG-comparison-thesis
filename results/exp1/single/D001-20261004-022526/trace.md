# Exp 1 single-question trace: D001

## Step 1 - Pre-flight checks and frozen configuration

[OK] kb_matches_manifest
[OK] golden_built_on_this_kb
[OK] index_built_on_this_kb
[OK] golden_matches_manifest
[OK] config_frozen_by_pilot
embedding=e5-base-v2  reranker=cross-encoder/ms-marco-MiniLM-L-6-v2  k=5  generator=openai/gpt-oss-120b (groq)  faithfulness-NLI=cross-encoder/nli-deberta-v3-base  config_hash=9ef9a119d53c

## Step 2 - Question, reference answer and golden evidence

qid=D001  type=direct_factual  answerable=True
QUESTION : What are the net sales and profit for order 34758?
REFERENCE: For order 34758, the order net sales for all items is 589.26 and the order profit for all items is 20.80.
EVIDENCE : ['ORD-34758']
> [ORD-34758] Order-level record: order 34758. Order 34758 was placed on 22 May 2016 by a Corporate segment customer and paid by DEBIT. Order status: ON_HOLD. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 24.60; 3 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 5% discount of 7.50, net sales 142.50 and profit -14.25; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 1% discount of 1.20, net sales 118.78 and profit 10.45. Order totals: gross sales 669.96, discounts 80.70, net sales 589.26 and profit 20.80. The order was shipped on 26 May 2016 by Standard Class to Dallas, Texas, United States (US Center region, USCA market). Scheduled shipping time was 4 days and actual shipping time was 4 days, exactly as scheduled. Delivery status: Shipping on time (late-delivery risk flag 0).

## Steps 3-4 - Exp 1: RAG 1 - Naive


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
latency ms: retrieval=44 expansion=0 rerank=0 grading=0 generation=881 total=925
tokens: answer prompt=2018 completion=93 reasoning=57 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 2: RAG 2 - Hybrid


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
latency ms: retrieval=68 expansion=0 rerank=0 grading=0 generation=697 total=765
tokens: answer prompt=2236 completion=96 reasoning=60 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 3: RAG 3 - Multi-Query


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
latency ms: retrieval=179 expansion=990 rerank=0 grading=0 generation=740 total=1910
tokens: answer prompt=1785 completion=92 reasoning=56 | rewrite prompt=184 completion=187 | grade prompt=None completion=None

## Steps 3-4 - Exp 4: RAG 4 - Reranking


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
latency ms: retrieval=39 expansion=0 rerank=1802 grading=0 generation=882 total=2723
tokens: answer prompt=2003 completion=95 reasoning=59 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 5: Baseline - no retrieval


### Step 3 - Retrieval

(no retrieval - the model only sees 'No documents were retrieved.')

### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

No documents were retrieved.

Question: What are the net sales and profit for order 34758?

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=0 expansion=0 rerank=0 grading=0 generation=627 total=627
tokens: answer prompt=280 completion=64 reasoning=38 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 6: RAG 5 - Corrective RAG


### Step 3 - Retrieval

round 1 - dense retrieval; query: What are the net sales and profit for order 34758?
  retrieval evaluator (GPT-OSS, call_role=retrieval_grade, parse_ok=True):
    ORD-34758                    relevant   <- golden evidence
    ORD-38238                    irrelevant
    ORD-33962                    irrelevant
    ORD-29455                    irrelevant
    ORD-5843                     irrelevant
    ORD-49650                    irrelevant
    ORD-61872                    irrelevant
    ORD-4910                     irrelevant
    ORD-15235                    irrelevant
    ORD-30973                    irrelevant
CRAG action: CORRECT  (relevant=1, partial=0)
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-34758 |  0.8407 | YES               |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-34758] Order-level record: order 34758. Order 34758 was placed on 22 May 2016 by a Corporate segment customer and paid by DEBIT. Order status: ON_HOLD. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 24.60; 3 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 5% discount of 7.50, net sales 142.50 and profit -14.25; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 1% discount of 1.20, net sales 118.78 and profit 10 ...[1129 chars total]

ANSWER (refused=False, finish=stop):
> The order’s net sales were 589.26 and its profit was 20.80 [ORD-34758].
latency ms: retrieval=75 expansion=0 rerank=0 grading=12 generation=558 total=645
tokens: answer prompt=580 completion=116 reasoning=82 | rewrite prompt=None completion=None | grade prompt=3861 completion=379

## Steps 3-4 - Exp 7: RAG 6 - Hybrid + Reranking


### Step 3 - Retrieval

dense top-5 : ['ORD-34758', 'ORD-38238', 'ORD-33962', 'ORD-29455', 'ORD-5843']
BM25  top-5 : ['ORD-34758', 'ORD-7441', 'ORD-39584', 'ORD-13052', 'ORD-7329']
RRF-fused top-5 (of 20 fused candidates sent to the cross-encoder): ['ORD-34758', 'ORD-61872', 'ORD-5843', 'ORD-29455', 'ORD-35580']
re-scored by cross-encoder; final order below is by cross-encoder score
|   rank | doc_id    |   score | golden evidence   |
|-------:|:----------|--------:|:------------------|
|      1 | ORD-34758 |  6.5543 | YES               |
|      2 | ORD-36609 |  2.55   |                   |
|      3 | ORD-4910  |  1.4055 |                   |
|      4 | ORD-11058 |  1.1709 |                   |
|      5 | ORD-38238 |  0.9294 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-34758] Order-level record: order 34758. Order 34758 was placed on 22 May 2016 by a Corporate segment customer and paid by DEBIT. Order status: ON_HOLD. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 24.60; 3 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 5% discount of 7.50, net sales 142.50 and profit -14.25; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 1% discount of 1.20, net sales 118.78 and profit 10 ...[6415 chars total]

ANSWER (refused=False, finish=stop):
> Order 34758 recorded net sales of 589.26 and a profit of 20.80【ORD-34758】.
latency ms: retrieval=74 expansion=0 rerank=1808 grading=0 generation=767 total=2649
tokens: answer prompt=2124 completion=87 reasoning=51 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 5-6 - Deterministic metrics + non-LLM RAGAS metrics (no LLM judge)

evaluator: non-LLM (RAGAS non-LLM metrics + NLI/number faithfulness)
NLI model: cross-encoder/nli-deberta-v3-base (entailment >= 0.5 AND numbers present in the premise)  complete=False

## Step 7 - Comparison across conditions

|                        |   Exp 1 RAG 1 - Naive |   Exp 2 RAG 2 - Hybrid |   Exp 3 RAG 3 - Multi-Query |   Exp 4 RAG 4 - Reranking |   Exp 5 Baseline - no retrieval |   Exp 6 RAG 5 - Corrective RAG |   Exp 7 RAG 6 - Hybrid + Reranking |
|:-----------------------|----------------------:|-----------------------:|----------------------------:|--------------------------:|--------------------------------:|-------------------------------:|-----------------------------------:|
| correct                |             1         |              1         |                   1         |                 1         |                       0         |                      1         |                          1         |
| answer_correctness     |             0.718188  |              0.71872   |                   0.71975   |                 0.71975   |                       0         |                      0.711938  |                          0.71975   |
| num_precision          |             1         |              1         |                   1         |                 1         |                     nan         |                      1         |                          1         |
| num_recall             |             1         |              1         |                   1         |                 1         |                       0         |                      1         |                          1         |
| citation_support       |             1         |              1         |                   1         |                 1         |                     nan         |                      1         |                          1         |
| faithfulness           |             1         |              1         |                   1         |                 1         |                     nan         |                      1         |                          1         |
| grounded_faithfulness  |             1         |              1         |                   1         |                 1         |                       1         |                      1         |                          1         |
| numeric_grounding      |             1         |              1         |                   1         |                 1         |                     nan         |                      1         |                          1         |
| answer_relevancy       |             0.890264  |              0.877024  |                   0.878663  |                 0.878663  |                       0         |                      0.854725  |                          0.878663  |
| context_precision      |             0.2       |              0.2       |                   0.2       |                 0.2       |                     nan         |                      1         |                          0.2       |
| context_recall         |             1         |              1         |                   1         |                 1         |                     nan         |                      1         |                          1         |
| context_precision_text |             1         |              1         |                   1         |                 1         |                     nan         |                      1         |                          1         |
| context_recall_text    |             1         |              1         |                   1         |                 1         |                     nan         |                      1         |                          1         |
| semantic_similarity    |             0.951527  |              0.952591  |                   0.954651  |                 0.954651  |                       0.67342   |                      0.939028  |                          0.954651  |
| rouge_l                |             0.512821  |              0.512821  |                   0.512821  |                 0.512821  |                       0.0526316 |                      0.512821  |                          0.512821  |
| bleu                   |             0.0531108 |              0.0531108 |                   0.0465648 |                 0.0465648 |                       0.0187775 |                      0.0501533 |                          0.0465648 |
| string_similarity      |             0.438095  |              0.466667  |                   0.466667  |                 0.466667  |                       0.190476  |                      0.380952  |                          0.466667  |
| refused                |             0         |              0         |                   0         |                 0         |                       1         |                      0         |                          0         |
| latency_total_ms       |           925.16      |            765.28      |                1909.95      |              2722.81      |                     626.7       |                    644.56      |                       2648.98      |
| tokens_total           |          2168         |           2392         |                2445         |              2157         |                     382         |                   5214         |                       2262         |
