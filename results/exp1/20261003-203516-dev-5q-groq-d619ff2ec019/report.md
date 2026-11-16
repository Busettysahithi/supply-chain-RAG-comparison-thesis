# Exp 1 run 20261003-203516-dev-5q-groq-d619ff2ec019

- split: dev, questions: D001, D003, D011, D013, D017
- conditions: RAG 1 - Naive, RAG 2 - Hybrid, RAG 3 - Multi-Query, RAG 4 - Reranking, Baseline - no retrieval
- generator: GPT-OSS 120B via Groq
- embedding: e5-base-v2, reranker: cross-encoder/ms-marco-MiniLM-L-6-v2, k=5
- RAGAS: no (deterministic metrics only)

## Summary by condition (means)

| condition_label         |   correct |   answer_correctness |   num_precision |   num_recall |   citation_validity |   citation_support |   evidence_hit |   evidence_recall |   refused |   latency_retrieval_ms |   latency_expansion_ms |   latency_generation_ms |   latency_total_ms |   tokens_total |
|:------------------------|----------:|---------------------:|----------------:|-------------:|--------------------:|-------------------:|---------------:|------------------:|----------:|-----------------------:|-----------------------:|------------------------:|-------------------:|---------------:|
| Baseline - no retrieval |       0.2 |                0     |         nan     |        0     |                 nan |            nan     |         nan    |            nan    |       1   |                  0     |                   0    |                  655.54 |            661.284 |          390.2 |
| RAG 1 - Naive           |       0.8 |                0.825 |           0.95  |        0.975 |                   1 |              1     |           1    |              1    |       0.2 |                178.726 |                   0    |                 1120.26 |           1302.92  |         2335.2 |
| RAG 2 - Hybrid          |       0.8 |                0.772 |           0.944 |        0.95  |                   1 |              0.893 |           1    |              1    |       0.2 |                155.67  |                   0    |                 1065.34 |           1228.89  |         2302.2 |
| RAG 3 - Multi-Query     |       0.6 |                0.574 |           0.872 |        0.725 |                   1 |              1     |           0.75 |              0.75 |       0.4 |                688.378 |                 981.58 |                 1038.16 |           2735.25  |         2813.2 |
| RAG 4 - Reranking       |       0.8 |                0.816 |           0.932 |        0.975 |                   1 |              1     |           1    |              1    |       0.2 |                139.982 |                   0    |                 1172.66 |           6122.56  |         2472.8 |

## Per question

- [D001](per_question/D001.md) (direct_factual): What are the net sales and profit for order 34758?
- [D003](per_question/D003.md) (comparative): How do the Golf and Technology departments compare regarding the number and share of items sold at a loss, and which department has the higher figures?
- [D011](per_question/D011.md) (risk_explanation): What shipping and delivery patterns are associated with late-delivery risk for the Water Sports product category?
- [D013](per_question/D013.md) (multi_condition): In the order records, what are the order date and shipping date for the order with a shipping mode of Same Day and a destination country of Honduras?
- [D017](per_question/D017.md) (unanswerable): What is the shipping insurance cost for order 14790?