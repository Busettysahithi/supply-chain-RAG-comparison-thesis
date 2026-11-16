# Statistical summary: run 20261003-203516-dev-5q-groq-d619ff2ec019

## Analysis A: 4 RAG architectures (Friedman / Cochran's Q, alpha = 0.05)

| metric               | primary   |   n |   k |   chi2 |       p |   kendall_w | mean_ranks                                                               |
|:---------------------|:----------|----:|----:|-------:|--------:|------------:|:-------------------------------------------------------------------------|
| answer_correctness   | True      |   4 |   4 |  1.583 | 0.6632  |      0.1319 | {"naive": 2.5, "hybrid": 2.125, "multiquery": 2.25, "rerank": 3.125}     |
| num_precision        | False     |   3 |   4 |  3     | 0.3916  |      0.3333 | {"naive": 3.0, "hybrid": 2.6667, "multiquery": 2.0, "rerank": 2.3333}    |
| num_recall           | False     |   4 |   4 |  2     | 0.5724  |      0.1667 | {"naive": 2.75, "hybrid": 2.25, "multiquery": 2.25, "rerank": 2.75}      |
| citation_validity    | False     |   3 |   4 |  0     | 1       |      0      | {}                                                                       |
| citation_support     | False     |   3 |   4 |  3     | 0.3916  |      0.3333 | {"naive": 2.6667, "hybrid": 2.0, "multiquery": 2.6667, "rerank": 2.6667} |
| evidence_recall      | False     |   4 |   4 |  3     | 0.3916  |      0.25   | {"naive": 2.625, "hybrid": 2.625, "multiquery": 2.125, "rerank": 2.625}  |
| evidence_mrr         | False     |   4 |   4 |  3     | 0.3916  |      0.25   | {"naive": 2.375, "hybrid": 2.625, "multiquery": 2.125, "rerank": 2.875}  |
| latency_total_ms     | False     |   5 |   4 | 13.56  | 0.00357 |      0.904  | {"naive": 1.6, "hybrid": 1.4, "multiquery": 3.0, "rerank": 4.0}          |
| latency_retrieval_ms | False     |   5 |   4 |  9.96  | 0.01891 |      0.664  | {"naive": 2.4, "hybrid": 2.0, "multiquery": 4.0, "rerank": 1.6}          |
| tokens_total         | False     |   5 |   4 |  9.72  | 0.0211  |      0.648  | {"naive": 2.2, "hybrid": 1.6, "multiquery": 4.0, "rerank": 2.2}          |

| metric           | primary   |   n |   Q |      p | rates                                                            |
|:-----------------|:----------|----:|----:|-------:|:-----------------------------------------------------------------|
| correct          | True      |   5 |   3 | 0.3916 | {"naive": 0.8, "hybrid": 0.8, "multiquery": 0.6, "rerank": 0.8}  |
| decision_correct | False     |   5 |   3 | 0.3916 | {"naive": 1.0, "hybrid": 1.0, "multiquery": 0.8, "rerank": 1.0}  |
| correct_refusal  | False     |   1 |   0 | 1      | {"naive": 1.0, "hybrid": 1.0, "multiquery": 1.0, "rerank": 1.0}  |
| false_refusal    | False     |   4 |   3 | 0.3916 | {"naive": 0.0, "hybrid": 0.0, "multiquery": 0.25, "rerank": 0.0} |
| evidence_hit     | False     |   4 |   3 | 0.3916 | {"naive": 1.0, "hybrid": 1.0, "multiquery": 0.75, "rerank": 1.0} |

### Pairwise (Holm-adjusted), only where the omnibus test was significant

| metric               | a          | b          |   n |   median_diff |   mean_diff |   W |      p |   rank_biserial |   rb_ci_low |   rb_ci_high |   p_holm | significant   |
|:---------------------|:-----------|:-----------|----:|--------------:|------------:|----:|-------:|----------------:|------------:|-------------:|---------:|:--------------|
| latency_total_ms     | naive      | hybrid     |   5 |        119.5  |       74.03 |   5 | 0.625  |         0.3333  |    -0.6     |          1   |   0.625  | False         |
| latency_total_ms     | naive      | multiquery |   5 |      -1509    |    -1432    |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| latency_total_ms     | naive      | rerank     |   5 |      -4690    |    -4820    |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| latency_total_ms     | hybrid     | multiquery |   5 |      -1428    |    -1506    |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| latency_total_ms     | hybrid     | rerank     |   5 |      -4862    |    -4894    |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| latency_total_ms     | multiquery | rerank     |   5 |      -3272    |    -3387    |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| latency_retrieval_ms | naive      | hybrid     |   5 |         14.61 |       23.06 |   5 | 0.625  |         0.3333  |    -0.8667  |          1   |   0.875  | False         |
| latency_retrieval_ms | naive      | multiquery |   5 |       -516.6  |     -509.7  |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| latency_retrieval_ms | naive      | rerank     |   5 |         58.3  |       38.74 |   2 | 0.1875 |         0.7333  |     0.06667 |          1   |   0.5625 | False         |
| latency_retrieval_ms | hybrid     | multiquery |   5 |       -550    |     -532.7  |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| latency_retrieval_ms | hybrid     | rerank     |   5 |         17.69 |       15.69 |   4 | 0.4375 |         0.4667  |    -0.6     |          1   |   0.875  | False         |
| latency_retrieval_ms | multiquery | rerank     |   5 |        534.2  |      548.4  |   0 | 0.0625 |         1       |     1       |          1   |   0.375  | False         |
| tokens_total         | naive      | hybrid     |   5 |         26    |       33    |   7 | 1      |         0.06667 |    -0.8667  |          1   |   1      | False         |
| tokens_total         | naive      | multiquery |   5 |       -468    |     -478    |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| tokens_total         | naive      | rerank     |   5 |         11    |     -137.6  |   6 | 0.8125 |        -0.2     |    -0.8667  |          1   |   1      | False         |
| tokens_total         | hybrid     | multiquery |   5 |       -425    |     -511    |   0 | 0.0625 |        -1       |    -1       |         -1   |   0.375  | False         |
| tokens_total         | hybrid     | rerank     |   5 |       -290    |     -170.6  |   2 | 0.1875 |        -0.7333  |    -1       |          0.2 |   0.5625 | False         |
| tokens_total         | multiquery | rerank     |   5 |        288    |      340.4  |   0 | 0.0625 |         1       |     1       |          1   |   0.375  | False         |



## Analysis B: each RAG vs no-retrieval baseline (Holm across 4)

| metric             | test     | a          | b        |   n |   median_diff |   mean_diff |   W |     p |   rank_biserial |   rb_ci_low |   rb_ci_high |   p_holm | significant   |   rate_a |   rate_b |   b_count |   c_count |   exact |   odds_ratio |   cohens_g |
|:-------------------|:---------|:-----------|:---------|----:|--------------:|------------:|----:|------:|----------------:|------------:|-------------:|---------:|:--------------|---------:|---------:|----------:|----------:|--------:|-------------:|-----------:|
| answer_correctness | wilcoxon | naive      | baseline |   4 |        0.799  |      0.8246 |   0 | 0.125 |               1 |           1 |            1 |      0.5 | False         |   nan    |    nan   |       nan |       nan |     nan |     nan      |      nan   |
| answer_correctness | wilcoxon | hybrid     | baseline |   4 |        0.7707 |      0.7722 |   0 | 0.125 |               1 |           1 |            1 |      0.5 | False         |   nan    |    nan   |       nan |       nan |     nan |     nan      |      nan   |
| answer_correctness | wilcoxon | multiquery | baseline |   4 |        0.7249 |      0.5738 |   0 | 0.25  |               1 |           1 |            1 |      0.5 | False         |   nan    |    nan   |       nan |       nan |     nan |     nan      |      nan   |
| answer_correctness | wilcoxon | rerank     | baseline |   4 |        0.7838 |      0.8158 |   0 | 0.125 |               1 |           1 |            1 |      0.5 | False         |   nan    |    nan   |       nan |       nan |     nan |     nan      |      nan   |
| num_recall         | wilcoxon | naive      | baseline |   4 |        1      |      0.975  |   0 | 0.125 |               1 |           1 |            1 |      0.5 | False         |   nan    |    nan   |       nan |       nan |     nan |     nan      |      nan   |
| num_recall         | wilcoxon | hybrid     | baseline |   4 |        1      |      0.95   |   0 | 0.125 |               1 |           1 |            1 |      0.5 | False         |   nan    |    nan   |       nan |       nan |     nan |     nan      |      nan   |
| num_recall         | wilcoxon | multiquery | baseline |   4 |        0.95   |      0.725  |   0 | 0.25  |               1 |           1 |            1 |      0.5 | False         |   nan    |    nan   |       nan |       nan |     nan |     nan      |      nan   |
| num_recall         | wilcoxon | rerank     | baseline |   4 |        1      |      0.975  |   0 | 0.125 |               1 |           1 |            1 |      0.5 | False         |   nan    |    nan   |       nan |       nan |     nan |     nan      |      nan   |
| correct            | mcnemar  | naive      | baseline |   5 |      nan      |    nan      | nan | 0.25  |             nan |         nan |          nan |      1   | False         |     0.8  |      0.2 |         3 |         0 |       1 |       7      |        0.5 |
| correct            | mcnemar  | hybrid     | baseline |   5 |      nan      |    nan      | nan | 0.25  |             nan |         nan |          nan |      1   | False         |     0.8  |      0.2 |         3 |         0 |       1 |       7      |        0.5 |
| correct            | mcnemar  | multiquery | baseline |   5 |      nan      |    nan      | nan | 0.5   |             nan |         nan |          nan |      1   | False         |     0.6  |      0.2 |         2 |         0 |       1 |       5      |        0.5 |
| correct            | mcnemar  | rerank     | baseline |   5 |      nan      |    nan      | nan | 0.25  |             nan |         nan |          nan |      1   | False         |     0.8  |      0.2 |         3 |         0 |       1 |       7      |        0.5 |
| decision_correct   | mcnemar  | naive      | baseline |   5 |      nan      |    nan      | nan | 0.125 |             nan |         nan |          nan |      0.5 | False         |     1    |      0.2 |         4 |         0 |       1 |       9      |        0.5 |
| decision_correct   | mcnemar  | hybrid     | baseline |   5 |      nan      |    nan      | nan | 0.125 |             nan |         nan |          nan |      0.5 | False         |     1    |      0.2 |         4 |         0 |       1 |       9      |        0.5 |
| decision_correct   | mcnemar  | multiquery | baseline |   5 |      nan      |    nan      | nan | 0.25  |             nan |         nan |          nan |      0.5 | False         |     0.8  |      0.2 |         3 |         0 |       1 |       7      |        0.5 |
| decision_correct   | mcnemar  | rerank     | baseline |   5 |      nan      |    nan      | nan | 0.125 |             nan |         nan |          nan |      0.5 | False         |     1    |      0.2 |         4 |         0 |       1 |       9      |        0.5 |
| correct_refusal    | mcnemar  | naive      | baseline |   1 |      nan      |    nan      | nan | 1     |             nan |         nan |          nan |      1   | False         |     1    |      1   |         0 |         0 |       1 |       1      |        0   |
| correct_refusal    | mcnemar  | hybrid     | baseline |   1 |      nan      |    nan      | nan | 1     |             nan |         nan |          nan |      1   | False         |     1    |      1   |         0 |         0 |       1 |       1      |        0   |
| correct_refusal    | mcnemar  | multiquery | baseline |   1 |      nan      |    nan      | nan | 1     |             nan |         nan |          nan |      1   | False         |     1    |      1   |         0 |         0 |       1 |       1      |        0   |
| correct_refusal    | mcnemar  | rerank     | baseline |   1 |      nan      |    nan      | nan | 1     |             nan |         nan |          nan |      1   | False         |     1    |      1   |         0 |         0 |       1 |       1      |        0   |
| false_refusal      | mcnemar  | naive      | baseline |   4 |      nan      |    nan      | nan | 0.125 |             nan |         nan |          nan |      0.5 | False         |     0    |      1   |         0 |         4 |       1 |       0.1111 |        0.5 |
| false_refusal      | mcnemar  | hybrid     | baseline |   4 |      nan      |    nan      | nan | 0.125 |             nan |         nan |          nan |      0.5 | False         |     0    |      1   |         0 |         4 |       1 |       0.1111 |        0.5 |
| false_refusal      | mcnemar  | multiquery | baseline |   4 |      nan      |    nan      | nan | 0.25  |             nan |         nan |          nan |      0.5 | False         |     0.25 |      1   |         0 |         3 |       1 |       0.1429 |        0.5 |
| false_refusal      | mcnemar  | rerank     | baseline |   4 |      nan      |    nan      | nan | 0.125 |             nan |         nan |          nan |      0.5 | False         |     0    |      1   |         0 |         4 |       1 |       0.1111 |        0.5 |
