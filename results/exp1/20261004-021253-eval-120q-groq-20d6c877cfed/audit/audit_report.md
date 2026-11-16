# Faithfulness metric audit - results

- labelled claims: 30 (annotator: Claude (AI-assisted pre-label, blind to metric verdict; to be confirmed by the student))
- accuracy: 0.600
- Cohen's kappa: 0.200
- hallucination detection: precision 0.200, recall 1.000, F1 0.333

| | metric: unsupported | metric: supported |
|---|---|---|
| manual: unsupported | 3 (TP) | 0 (FN) |
| manual: supported | 12 (FP) | 15 (TN) |

## Disagreements

| audit_id   | experiment                       | claim                                                                                                                                                                                                           | metric_verdict   | label     | label_notes                                                                        |
|:-----------|:---------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------|:----------|:-----------------------------------------------------------------------------------|
| A01        | Exp 6 RAG 5 - Corrective RAG     | In the Oceania region 54.0% of the 10,148 order items were delivered late, which is 0.8 percentage points lower than the dataset‑wide late‑delivery rate of 54.8%.                                              | unsupported      | supported | All facts and numbers match the evidence.                                          |
| A02        | Exp 6 RAG 5 - Corrective RAG     | Across the four years the rate increased from 2015 to 2016, decreased in 2017, and then increased again in the 2018 January snapshot.                                                                           | unsupported      | supported | Direction correct: 54.9 -> 55.1 -> 54.4 -> 56.3%.                                  |
| A03        | Exp 7 RAG 6 - Hybrid + Reranking | Both net sales and total profit are lower in the 2018 January data than in 2017, and the profit margin is also slightly reduced.                                                                                | unsupported      | supported | All three decreases correct (net sales, profit, margin 12.3->11.4).                |
| A07        | Exp 2 RAG 2 - Hybrid             | Compared with 2015, the late‑delivery share rose slightly, advance‑shipping fell modestly, on‑time shipping increased a bit, and cancellations decreased marginally.                                            | unsupported      | supported | All four directions correct (54.9->55.1, 23.3->22.7, 17.5->18.0, 4.3->4.2).        |
| A08        | Exp 3 RAG 3 - Multi-Query        | Thus, from 2017 to the January‑only 2018 sample, scheduled shipping time fell by 0.05 days, actual shipping time stayed the same, and the average difference increased by 0.05 days [ YEAR-2017 ][ YEAR-2018 ]. | unsupported      | supported | Derived differences correct (2.94->2.89 = -0.05; 3.50 same; +0.56->+0.61 = +0.05). |
| A12        | Exp 2 RAG 2 - Hybrid             | The loss‑selling share is higher in Health and Beauty (23.5% vs 21.1%).                                                                                                                                         | unsupported      | supported | All facts and numbers match the evidence.                                          |
| A16        | Exp 2 RAG 2 - Hybrid             | In the Discs Shop department, 1,103 of 2,026 order items (54.4%) were delivered late, which is 0.4 percentage points lower than the dataset‑wide rate.                                                          | unsupported      | supported | All facts and numbers match the evidence.                                          |
| A19        | Exp 1 RAG 1 - Naive              | Compared with 2017, net sales fell by 10,312,957.87, total profit fell by 1,270,243.22, and the profit margin declined by 0.9 percentage points.                                                                | unsupported      | supported | Derived differences arithmetically correct (10,312,957.87; 1,270,243.22; 0.9 pp).  |
| A22        | Exp 4 RAG 4 - Reranking          | In the January‑only 2018 sample net sales were 297,952.05, total profit 33,841.89, and a profit margin of 11.4 % of net sales [ YEAR-2018 ].                                                                    | unsupported      | supported | All facts and numbers match the evidence.                                          |
| A24        | Exp 7 RAG 6 - Hybrid + Reranking | The Home Office‑segment order placed on 4 August 2015 in the Europe market contained the product Perfect Fitness Perfect Rip Deck (3 units).                                                                    | unsupported      | supported | All facts and numbers match the evidence.                                          |
| A25        | Exp 4 RAG 4 - Reranking          | the share of loss‑selling items followed the same pattern, increasing marginally before decreasing.                                                                                                             | unsupported      | supported | 18.7 -> 18.9 -> 18.5%: up then down, correct.                                      |
| A29        | Exp 1 RAG 1 - Naive              | In the 2018 sample (which only includes January) net sales were 297,952.05, total profit 33,841.89, and a profit margin of 11.4 % of net sales [ YEAR-2018 ].                                                   | unsupported      | supported | All facts and numbers match the evidence.                                          |
## Population-weighted estimates

The sample is stratified 50/50 by metric verdict, so sample accuracy/kappa over-represent flagged claims.
Re-weighted to the claim pool (1234 claims; metric flags 21.9% as unsupported):

- precision of 'unsupported' flags: 0.20 (95% Wilson CI 0.07-0.45, n=15)
- share of metric-supported claims that are truly supported: 1.00 (n=15)
- population-weighted accuracy: 0.825
- estimated TRUE unsupported-claim rate: 4.4% (metric reports 21.9%)

## False-alarm patterns (NLI cannot verify these)

1. Directional summaries without numbers (rose slightly / fell modestly) - A02, A03, A07, A25
2. Correctly derived differences (fell by 0.05 days; fell by 10,312,957.87) - A08, A19
3. Facts combined from different sentences of one document - A01, A16, A22, A24, A29
4. Comparison that does not name the second entity ('(23.5% vs 21.1%)') - A12

Labels: AI-assisted pre-labels made blind to the metric verdict; they must be confirmed or corrected by the student (edit `label` in faithfulness_audit.csv and re-run `compute`).
