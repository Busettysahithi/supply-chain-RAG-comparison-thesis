# Exp 1 single-question trace: D013

## Step 1 - Pre-flight checks and frozen configuration

[OK] kb_matches_manifest
[OK] golden_built_on_this_kb
[OK] index_built_on_this_kb
[OK] golden_matches_manifest
[OK] config_frozen_by_pilot
embedding=e5-base-v2  reranker=cross-encoder/ms-marco-MiniLM-L-6-v2  k=5  generator=openai/gpt-oss-120b (groq)  faithfulness-NLI=cross-encoder/nli-deberta-v3-base  config_hash=15f3e0b96526

## Step 2 - Question, reference answer and golden evidence

qid=D013  type=multi_condition  answerable=True
QUESTION : In the order records, what are the order date and shipping date for the order with a shipping mode of Same Day and a destination country of Honduras?
REFERENCE: The order was placed on 27 March 2015 and was shipped on 27 March 2015.
EVIDENCE : ['ORD-5843']
> [ORD-5843] Order-level record: order 5843. Order 5843 was placed on 27 March 2015 by a Consumer segment customer and paid by TRANSFER. Order status: SUSPECTED_FRAUD. It contained 4 items: 1 x Diamondback Women's Serene Classic Comfort Bi (Camping & Hiking category, Fan Shop department) at a unit price of 299.98 with a 15% discount of 45.00, net sales 254.98 and profit 76.49; 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 157.43; 1 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 25% discount of 12.50, net sales 37.50 and profit 18.00; 1 x Pelican Sunstream 100 Kayak (Water Sports category, Fan Shop department) at a unit price of 199.99 with a 5% discount of 10.00, net sales 189.99 and profit -13.49. Order totals: gross sales 949.95, discounts 139.50, net sales 810.45 and profit 238.43. The order was shipped on 27 March 2015 by Same Day to Tegucigalpa, Francisco Morazán, Honduras (Central America region, LATAM market). Scheduled shipping time was 0 days and actual shipping time was 0 days, exactly as scheduled. Delivery status: Shipping canceled (late-delivery risk flag 0).

## Steps 3-4 - Exp 1: RAG 1 - Naive


### Step 3 - Retrieval

|   rank | doc_id              |   score | golden evidence   |
|-------:|:--------------------|--------:|:------------------|
|      1 | ORD-6782            |  0.8398 |                   |
|      2 | ORD-55082           |  0.8382 |                   |
|      3 | REG-central-america |  0.8328 |                   |
|      4 | ORD-5843            |  0.8285 | YES               |
|      5 | SHIP-same-day       |  0.828  |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-6782] Order-level record: order 6782. Order 6782 was placed on 9 April 2015 by a Home Office segment customer and paid by PAYMENT. Order status: PENDING_PAYMENT. It contained 3 items: 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 6% discount of 22.00, net sales 377.98 and profit 173.87; 1 x Pelican Sunstream 100 Kayak (Water Sports category, Fan Shop department) at a unit price of 199.99 with a 25% discount of 50.00, net sales 149.99 and profit 73.50; 3 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 17% discount of 30.59, net sales 149.38 and pro ...[6110 chars total]

ANSWER (refused=False, finish=stop):
> The order was placed on 27 March 2015 and was shipped on 27 March 2015 [ORD-5843].
latency ms: retrieval=79 expansion=0 rerank=0 grading=0 generation=1222 total=1300
tokens: answer prompt=1994 completion=137 reasoning=98 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 2: RAG 2 - Hybrid


### Step 3 - Retrieval

dense top-5 : ['ORD-6782', 'ORD-55082', 'REG-central-america', 'ORD-5843', 'SHIP-same-day']
BM25  top-5 : ['ORD-55082', 'ORD-5843', 'ORD-6782', 'ORD-52978', 'ORD-59765']
fused with RRF, score = sum 1/(60 + rank)
|   rank | doc_id        |   score | golden evidence   |
|-------:|:--------------|--------:|:------------------|
|      1 | ORD-55082     |  0.0325 |                   |
|      2 | ORD-6782      |  0.0323 |                   |
|      3 | ORD-5843      |  0.0318 | YES               |
|      4 | SHIP-same-day |  0.0303 |                   |
|      5 | ORD-61077     |  0.0289 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-55082] Order-level record: order 55082. Order 55082 was placed on 15 March 2017 by a Consumer segment customer and paid by CASH. Order status: CLOSED. It contained 2 items: 4 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 13% discount of 26.00, net sales 174.00 and profit -269.70; 2 x O'Brien Men's Neoprene Life Vest (Indoor/Outdoor Games category, Fan Shop department) at a unit price of 49.98 with a 1% discount of 1.00, net sales 98.96 and profit -272.14. Order totals: gross sales 299.96, discounts 27.00, net sales 272.96 and profit -541.84. The order was shipped on 18 March 2017 by Standard Class to Teguci ...[5659 chars total]

ANSWER (refused=False, finish=stop):
> The order shipped by Same Day to Honduras (order 5843) was placed on 27 March 2015 and was also shipped on 27 March 2015【ORD-5843】.
latency ms: retrieval=90 expansion=0 rerank=0 grading=0 generation=874 total=963
tokens: answer prompt=1866 completion=177 reasoning=125 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 3: RAG 3 - Multi-Query


### Step 3 - Retrieval

GPT-OSS query rewrites (separate call, call_role=query_rewrite):
  1. What are the order date and shipping date for orders that use the Same Day shipping mode and are destined for Honduras?
  2. Retrieve the order date and shipping date for any order with shipping mode set to Same Day and destination country Honduras.
  3. Show me the order date and shipping date for the order where the shipping mode is Same Day and the destination country is Honduras.
each query -> dense top-5; merged by max cosine score
|   rank | doc_id              |   score | golden evidence   |
|-------:|:--------------------|--------:|:------------------|
|      1 | ORD-55082           |  0.8506 |                   |
|      2 | ORD-6782            |  0.8483 |                   |
|      3 | SHIP-same-day       |  0.8458 |                   |
|      4 | REG-central-america |  0.8437 |                   |
|      5 | ORD-61077           |  0.8366 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-55082] Order-level record: order 55082. Order 55082 was placed on 15 March 2017 by a Consumer segment customer and paid by CASH. Order status: CLOSED. It contained 2 items: 4 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 13% discount of 26.00, net sales 174.00 and profit -269.70; 2 x O'Brien Men's Neoprene Life Vest (Indoor/Outdoor Games category, Fan Shop department) at a unit price of 49.98 with a 1% discount of 1.00, net sales 98.96 and profit -272.14. Order totals: gross sales 299.96, discounts 27.00, net sales 272.96 and profit -541.84. The order was shipped on 18 March 2017 by Standard Class to Teguci ...[5717 chars total]

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=255 expansion=859 rerank=0 grading=0 generation=788 total=1903
tokens: answer prompt=1874 completion=129 reasoning=103 | rewrite prompt=201 completion=128 | grade prompt=None completion=None

## Steps 3-4 - Exp 4: RAG 4 - Reranking


### Step 3 - Retrieval

first-stage dense top-5 (of 20 candidates): ['ORD-6782', 'ORD-55082', 'REG-central-america', 'ORD-5843', 'SHIP-same-day']
re-scored by cross-encoder; final order below is by cross-encoder score
|   rank | doc_id            |   score | golden evidence   |
|-------:|:------------------|--------:|:------------------|
|      1 | SHIP-same-day     |  2.8628 |                   |
|      2 | ORD-5843          |  0.7719 | YES               |
|      3 | SHIP-first-class  |  0.2771 |                   |
|      4 | REG-caribbean     |  0.1346 |                   |
|      5 | SHIP-second-class |  0.1202 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[SHIP-same-day] Shipping mode summary: Same Day. This summary describes all 9,737 order items (3,571 orders) shipped by Same Day in the DataCo dataset, with order dates from 2 January 2015 to 31 January 2018, representing 5.4% of all order items. Of these items, 4,454 (45.7%) were delivered late, 0 (0.0%) were shipped in advance, 4,839 (49.7%) were shipped on time and 444 (4.6%) were cancelled. The late-delivery rate of 45.7% is 9.1 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 0.00 days and actual shipping time averaged 0.48 days, an average difference of +0.48 days. By market, late-delivery rates were 44.0% for Africa, 46.4% for E ...[6686 chars total]

ANSWER (refused=False, finish=stop):
> The order was placed on 27 March 2015 and was shipped on 27 March 2015 [ORD-5843].
latency ms: retrieval=81 expansion=0 rerank=1639 grading=0 generation=954 total=2673
tokens: answer prompt=2175 completion=161 reasoning=122 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 5: Baseline - no retrieval


### Step 3 - Retrieval

(no retrieval - the model only sees 'No documents were retrieved.')

### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

No documents were retrieved.

Question: In the order records, what are the order date and shipping date for the order with a shipping mode of Same Day and a destination country of Honduras?

ANSWER (refused=True, finish=stop):
> I cannot answer this question because the retrieved DataCo evidence does not contain enough information.
latency ms: retrieval=0 expansion=0 rerank=0 grading=0 generation=581 total=581
tokens: answer prompt=297 completion=65 reasoning=39 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 3-4 - Exp 6: RAG 5 - Corrective RAG


### Step 3 - Retrieval

round 1 - dense retrieval; query: In the order records, what are the order date and shipping date for the order with a shipping mode of Same Day and a destination country of Honduras?
  retrieval evaluator (GPT-OSS, call_role=retrieval_grade, parse_ok=True):
    ORD-6782                     irrelevant
    ORD-55082                    irrelevant
    REG-central-america          partial
    ORD-5843                     relevant   <- golden evidence
    SHIP-same-day                irrelevant
    ORD-61077                    irrelevant
    ORD-26276                    irrelevant
    REG-caribbean                irrelevant
    SHIP-standard-class          irrelevant
    SHIP-first-class             irrelevant
CRAG action: CORRECT  (relevant=1, partial=1)
|   rank | doc_id              |   score | golden evidence   |
|-------:|:--------------------|--------:|:------------------|
|      1 | ORD-5843            |  0.8285 | YES               |
|      2 | REG-central-america |  0.8328 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[ORD-5843] Order-level record: order 5843. Order 5843 was placed on 27 March 2015 by a Consumer segment customer and paid by TRANSFER. Order status: SUSPECTED_FRAUD. It contained 4 items: 1 x Diamondback Women's Serene Classic Comfort Bi (Camping & Hiking category, Fan Shop department) at a unit price of 299.98 with a 15% discount of 45.00, net sales 254.98 and profit 76.49; 1 x Field & Stream Sportsman 16 Gun Fire Safe (Fishing category, Fan Shop department) at a unit price of 399.98 with a 18% discount of 72.00, net sales 327.98 and profit 157.43; 1 x Nike Men's Dri-FIT Victory Golf Polo (Women's Apparel category, Golf department) at a unit price of 50.00 with a 25% discount of ...[2789 chars total]

ANSWER (refused=False, finish=stop):
> The order was placed on 27 March 2015 and shipped on 27 March 2015 by Same Day to Honduras [ORD-5843].
latency ms: retrieval=70 expansion=0 rerank=0 grading=16 generation=504 total=589
tokens: answer prompt=1042 completion=134 reasoning=89 | rewrite prompt=None completion=None | grade prompt=3623 completion=859

## Steps 3-4 - Exp 7: RAG 6 - Hybrid + Reranking


### Step 3 - Retrieval

dense top-5 : ['ORD-6782', 'ORD-55082', 'REG-central-america', 'ORD-5843', 'SHIP-same-day']
BM25  top-5 : ['ORD-55082', 'ORD-5843', 'ORD-6782', 'ORD-52978', 'ORD-59765']
RRF-fused top-5 (of 20 fused candidates sent to the cross-encoder): ['ORD-55082', 'ORD-6782', 'ORD-5843', 'SHIP-same-day', 'ORD-61077']
re-scored by cross-encoder; final order below is by cross-encoder score
|   rank | doc_id                |   score | golden evidence   |
|-------:|:----------------------|--------:|:------------------|
|      1 | SHIP-same-day         |  2.8628 |                   |
|      2 | ORD-52978             |  0.8807 |                   |
|      3 | ORD-5843              |  0.7719 | YES               |
|      4 | PROF-shipping-on-time |  0.4362 |                   |
|      5 | SHIP-first-class      |  0.2771 |                   |


### Step 4 - Prompt sent to the generator (user message, truncated) and answer

Documents:

[SHIP-same-day] Shipping mode summary: Same Day. This summary describes all 9,737 order items (3,571 orders) shipped by Same Day in the DataCo dataset, with order dates from 2 January 2015 to 31 January 2018, representing 5.4% of all order items. Of these items, 4,454 (45.7%) were delivered late, 0 (0.0%) were shipped in advance, 4,839 (49.7%) were shipped on time and 444 (4.6%) were cancelled. The late-delivery rate of 45.7% is 9.1 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 0.00 days and actual shipping time averaged 0.48 days, an average difference of +0.48 days. By market, late-delivery rates were 44.0% for Africa, 46.4% for E ...[6672 chars total]

ANSWER (refused=False, finish=stop):
> The order placed on 27 March 2015 was shipped on 27 March 2015 by Same Day to Honduras (Tegucigalpa, Francisco Morazán)【ORD-5843】.
latency ms: retrieval=97 expansion=0 rerank=1577 grading=0 generation=897 total=2570
tokens: answer prompt=2151 completion=152 reasoning=96 | rewrite prompt=None completion=None | grade prompt=None completion=None

## Steps 5-6 - Deterministic metrics + non-LLM RAGAS metrics (no LLM judge)

evaluator: non-LLM (RAGAS non-LLM metrics + NLI/number faithfulness)
NLI model: cross-encoder/nli-deberta-v3-base (entailment >= 0.5 AND numbers present in the premise)  complete=False

## Step 7 - Comparison across conditions

|                        |   Exp 1 RAG 1 - Naive |   Exp 2 RAG 2 - Hybrid |   Exp 3 RAG 3 - Multi-Query |   Exp 4 RAG 4 - Reranking |   Exp 5 Baseline - no retrieval |   Exp 6 RAG 5 - Corrective RAG |   Exp 7 RAG 6 - Hybrid + Reranking |
|:-----------------------|----------------------:|-----------------------:|----------------------------:|--------------------------:|--------------------------------:|-------------------------------:|-----------------------------------:|
| correct                |              1        |               1        |                   0         |                  1        |                       0         |                       1        |                           1        |
| answer_correctness     |              0.982131 |               0.822585 |                   0         |                  0.982131 |                       0         |                       0.861986 |                           0.789005 |
| num_precision          |              1        |               1        |                 nan         |                  1        |                     nan         |                       1        |                           1        |
| num_recall             |              1        |               1        |                   0         |                  1        |                       0         |                       1        |                           1        |
| citation_support       |              1        |               1        |                 nan         |                  1        |                     nan         |                       1        |                           1        |
| faithfulness           |              0        |               1        |                   1         |                  0        |                     nan         |                       0        |                           0        |
| grounded_faithfulness  |              0        |               1        |                   1         |                  0        |                       1         |                       0        |                           0        |
| numeric_grounding      |              1        |               1        |                 nan         |                  1        |                     nan         |                       1        |                           1        |
| answer_relevancy       |              0.806637 |               0.868386 |                   0         |                  0.806637 |                       0         |                       0.872158 |                           0.860972 |
| context_precision      |              0.2      |               0.2      |                   0         |                  0.2      |                     nan         |                       0.5      |                           0.2      |
| context_recall         |              1        |               1        |                   0         |                  1        |                     nan         |                       1        |                           1        |
| context_precision_text |              0.916667 |               0.95     |                   0.866667  |                  0.5      |                     nan         |                       1        |                           0.583333 |
| context_recall_text    |              1        |               1        |                   1         |                  1        |                     nan         |                       1        |                           1        |
| semantic_similarity    |              0.964263 |               0.875939 |                   0.715355  |                  0.964263 |                       0.715355  |                       0.900443 |                           0.875307 |
| rouge_l                |              0.9375   |               0.731707 |                   0.0666667 |                  0.9375   |                       0.0666667 |                       0.777778 |                           0.666667 |
| bleu                   |              0.782879 |               0.370305 |                   0.0244559 |                  0.782879 |                       0.0244559 |                       0.5102   |                           0.34185  |
| string_similarity      |              0.792683 |               0.496183 |                   0.230769  |                  0.792683 |                       0.230769  |                       0.558824 |                           0.376923 |
| refused                |              0        |               0        |                   1         |                  0        |                       1         |                       0        |                           0        |
| latency_total_ms       |           1300.18     |             963.32     |                1902.67      |               2672.99     |                     580.8       |                     588.56     |                        2569.84     |
| tokens_total           |           2229        |            2168        |                2482         |               2458        |                     401         |                    6427        |                        2399        |
