# Faithfulness metric audit sheet

Label each claim **supported** if the evidence text entails it (all facts and numbers, correct entity), otherwise **unsupported**. Judge against the evidence only - not general knowledge.

## A01 - Exp 6 RAG 5 - Corrective RAG - Q066 (risk_explanation)

**Question:** What historical patterns and shipping time metrics are associated with late-delivery risk for orders in the Oceania region?

**Claim:** In the Oceania region 54.0% of the 10,148 order items were delivered late, which is 0.8 percentage points lower than the dataset‑wide late‑delivery rate of 54.8%.

**Evidence (REG-oceania):**

> [REG-oceania] Region summary: Oceania. This summary describes all 10,148 order items (4,362 orders) delivered to the Oceania region in the DataCo dataset, with order dates from 24 October 2015 to 31 January 2018, representing 5.6% of all order items. Of these items, 5,482 (54.0%) were delivered late, 2,324 (22.9%) were shipped in advance, 1,927 (19.0%) were shipped on time and 415 (4.1%) were cancelled. The late-delivery rate of 54.0% is 0.8 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 76.8% for Second Class, 93.0% for First Class and 40.6% for Same Day. Gross sales totalled 2,016,654.16, discounts 206,660.62, net sales 1,809,996.53 and total profit 201,478.02, a profit margin of 11.1% of net sales. Average profit per item was 20.89 for late deliveries and 18.64 for deliveries that were not late. 1,944 items (19.2%) were sold at a loss. The most frequent product categories were Cleats (1,236 items), Men's Footwear (1,142 items) and Women's Apparel (1,019 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A02 - Exp 6 RAG 5 - Corrective RAG - Q093 (trend)

**Question:** How did the late-delivery rate change across the years 2015, 2016, 2017, and 2018 (noting that 2018 covers January only), and what were the specific rates for each year?

**Claim:** Across the four years the rate increased from 2015 to 2016, decreased in 2017, and then increased again in the 2018 January snapshot.

**Evidence (YEAR-2015;YEAR-2016;YEAR-2017;YEAR-2018):**

> [YEAR-2015] Yearly summary: 2015. This summary describes all 62,650 order items (20,904 orders) ordered in 2015 in the DataCo dataset, with order dates from 1 January 2015 to 31 December 2015, representing 34.7% of all order items. Of these items, 34,372 (54.9%) were delivered late, 14,597 (23.3%) were shipped in advance, 10,985 (17.5%) were shipped on time and 2,696 (4.3%) were cancelled. The late-delivery rate of 54.9% is 0.1 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.93 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 77.1% for Second Class, 95.8% for First Class and 44.6% for Same Day. Gross sales totalled 12,340,831.19, discounts 1,251,303.05, net sales 11,089,543.43 and total profit 1,318,856.90, a profit margin of 11.9% of net sales. Average profit per item was 20.46 for late deliveries and 21.77 for deliveries that were not late. 11,706 items (18.7%) were sold at a loss. The most frequent product categories were Cleats (8,915 items), Men's Footwear (7,932 items) and Women's Apparel (7,619 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2016] Yearly summary: 2016. This summary describes all 62,550 order items (20,859 orders) ordered in 2016 in the DataCo dataset, with order dates from 1 January 2016 to 31 December 2016, representing 34.7% of all order items. Of these items, 34,446 (55.1%) were delivered late, 14,199 (22.7%) were shipped in advance, 11,281 (18.0%) were shipped on time and 2,624 (4.2%) were cancelled. The late-delivery rate of 55.1% is 0.3 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.92 days and actual shipping time averaged 3.49 days, an average difference of +0.57 days. By shipping mode, late-delivery rates were 38.4% for Standard Class, 76.8% for Second Class, 95.5% for First Class and 43.2% for Same Day. Gross sales totalled 12,303,817.08, discounts 1,247,835.53, net sales 11,055,996.64 and total profit 1,310,119.07, a profit margin of 11.8% of net sales. Average profit per item was 20.46 for late deliveries and 21.54 for deliveries that were not late. 11,808 items (18.9%) were sold at a loss. The most frequent product categories were Cleats (8,994 items), Men's Footwear (8,188 items) and Women's Apparel (7,689 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2018] Yearly summary: 2018. This summary describes all 2,123 order items (2,123 orders) ordered in 2018 in the DataCo dataset, with order dates from 1 January 2018 to 31 January 2018, representing 1.2% of all order items. Of these items, 1,195 (56.3%) were delivered late, 468 (22.0%) were shipped in advance, 374 (17.6%) were shipped on time and 86 (4.1%) were cancelled. The late-delivery rate of 56.3% is 1.5 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.89 days and actual shipping time averaged 3.50 days, an average difference of +0.61 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.1% for Second Class, 97.9% for First Class and 41.7% for Same Day. Gross sales totalled 331,650.11, discounts 33,699.93, net sales 297,952.05 and total profit 33,841.89, a profit margin of 11.4% of net sales. Average profit per item was 17.96 for late deliveries and 13.34 for deliveries that were not late. 409 items (19.3%) were sold at a loss. The most frequent product categories were Video Games (610 items), Women's Clothing (378 items) and Toys (276 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A03 - Exp 7 RAG 6 - Hybrid + Reranking - Q089 (trend)

**Question:** How did our net sales, total profit, and profit margin of net sales change from 2017 to 2018, considering that the data for 2018 only covers January?

**Claim:** Both net sales and total profit are lower in the 2018 January data than in 2017, and the profit margin is also slightly reduced.

**Evidence (YEAR-2017;YEAR-2018):**

> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2018] Yearly summary: 2018. This summary describes all 2,123 order items (2,123 orders) ordered in 2018 in the DataCo dataset, with order dates from 1 January 2018 to 31 January 2018, representing 1.2% of all order items. Of these items, 1,195 (56.3%) were delivered late, 468 (22.0%) were shipped in advance, 374 (17.6%) were shipped on time and 86 (4.1%) were cancelled. The late-delivery rate of 56.3% is 1.5 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.89 days and actual shipping time averaged 3.50 days, an average difference of +0.61 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.1% for Second Class, 97.9% for First Class and 41.7% for Same Day. Gross sales totalled 331,650.11, discounts 33,699.93, net sales 297,952.05 and total profit 33,841.89, a profit margin of 11.4% of net sales. Average profit per item was 17.96 for late deliveries and 13.34 for deliveries that were not late. 409 items (19.3%) were sold at a loss. The most frequent product categories were Video Games (610 items), Women's Clothing (378 items) and Toys (276 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A04 - Exp 7 RAG 6 - Hybrid + Reranking - Q067 (risk_explanation)

**Question:** What patterns and shipping metrics are associated with late-delivery risk in the USCA market?

**Claim:** A sample order (39059) shipped by Standard Class to the USCA market was scheduled for 4 days, arrived in 5 days, and was flagged as a late delivery.

**Evidence (MKT-usca):**

> [MKT-usca] Market summary: USCA. This summary describes all 25,799 order items (8,579 orders) delivered to the USCA market in the DataCo dataset, with order dates from 1 April 2016 to 16 January 2017, representing 14.3% of all order items. Of these items, 14,138 (54.8%) were delivered late, 5,831 (22.6%) were shipped in advance, 4,658 (18.1%) were shipped on time and 1,172 (4.5%) were cancelled. The late-delivery rate of 54.8% is 0.0 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.92 days and actual shipping time averaged 3.48 days, an average difference of +0.57 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 76.7% for Second Class, 95.2% for First Class and 44.4% for Same Day. Gross sales totalled 5,066,528.61, discounts 513,034.82, net sales 4,553,499.87 and total profit 564,313.78, a profit margin of 12.4% of net sales. Average profit per item was 21.26 for late deliveries and 22.61 for deliveries that were not late. 4,812 items (18.7%) were sold at a loss. The most frequent product categories were Cleats (3,723 items), Men's Footwear (3,388 items) and Women's Apparel (3,215 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A05 - Exp 7 RAG 6 - Hybrid + Reranking - Q018 (comparative)

**Question:** How do the Discs Shop and Fitness departments compare regarding their number of order items, number of orders, and their share of all order items?

**Claim:** The Discs Shop department includes 2,026 order items (2,026 orders) and represents 1.1 % of all order items.

**Evidence (DEPT-discs-shop;DEPT-fitness):**

> [DEPT-discs-shop] Department summary: Discs Shop. This summary describes all 2,026 order items (2,026 orders) from the Discs Shop department in the DataCo dataset, with order dates from 8 October 2017 to 31 January 2018, representing 1.1% of all order items. Of these items, 1,103 (54.4%) were delivered late, 469 (23.1%) were shipped in advance, 371 (18.3%) were shipped on time and 83 (4.1%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 3.01 days and actual shipping time averaged 3.56 days, an average difference of +0.55 days. By shipping mode, late-delivery rates were 39.5% for Standard Class, 76.1% for Second Class, 94.6% for First Class and 51.5% for Same Day. Gross sales totalled 228,887.73, discounts 23,213.73, net sales 205,675.90 and total profit 24,193.12, a profit margin of 11.8% of net sales. Average profit per item was 11.15 for late deliveries and 12.89 for deliveries that were not late. 399 items (19.7%) were sold at a loss. The most frequent product categories were Video Games (838 items), DVDs (483 items) and Music (434 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [DEPT-fitness] Department summary: Fitness. This summary describes all 2,479 order items (2,437 orders) from the Fitness department in the DataCo dataset, with order dates from 1 January 2015 to 31 January 2018, representing 1.4% of all order items. Of these items, 1,377 (55.5%) were delivered late, 572 (23.1%) were shipped in advance, 425 (17.1%) were shipped on time and 105 (4.2%) were cancelled. The late-delivery rate of 55.5% is 0.7 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.92 days and actual shipping time averaged 3.51 days, an average difference of +0.58 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 78.2% for Second Class, 96.7% for First Class and 46.2% for Same Day. Gross sales totalled 397,050.89, discounts 39,893.63, net sales 357,158.26 and total profit 46,538.06, a profit margin of 13.0% of net sales. Average profit per item was 18.66 for late deliveries and 18.92 for deliveries that were not late. 438 items (17.7%) were sold at a loss. The most frequent product categories were Baseball & Softball (632 items), Hockey (614 items) and Sporting Goods (357 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A06 - Exp 3 RAG 3 - Multi-Query - Q030 (category_level)

**Question:** What is the late-delivery rate for the Shop By Sport product category, and how does it compare to the dataset-wide late-delivery rate?

**Claim:** The overall dataset‑wide late‑delivery rate is 54.8%.

**Evidence (CAT-shop-by-sport):**

> [CAT-shop-by-sport] Product category summary: Shop By Sport. This summary describes all 10,984 order items (10,136 orders) in the Shop By Sport category in the DataCo dataset, with order dates from 1 January 2015 to 2 October 2017, representing 6.1% of all order items. Of these items, 6,058 (55.2%) were delivered late, 2,536 (23.1%) were shipped in advance, 1,921 (17.5%) were shipped on time and 469 (4.3%) were cancelled. The late-delivery rate of 55.2% is 0.4 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.92 days and actual shipping time averaged 3.49 days, an average difference of +0.58 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 77.4% for Second Class, 95.6% for First Class and 46.0% for Same Day. Gross sales totalled 1,309,522.02, discounts 132,338.73, net sales 1,177,185.62 and total profit 129,813.96, a profit margin of 11.0% of net sales. Average profit per item was 12.66 for late deliveries and 10.79 for deliveries that were not late. 2,154 items (19.6%) were sold at a loss. By customer segment, items were 52.5% Consumer, 29.7% Corporate and 17.8% Home Office. These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A07 - Exp 2 RAG 2 - Hybrid - Q086 (trend)

**Question:** How did the breakdown of delivery statuses, including late delivery, advance shipping, shipping on time, and shipping canceled, change from 2015 to 2016?

**Claim:** Compared with 2015, the late‑delivery share rose slightly, advance‑shipping fell modestly, on‑time shipping increased a bit, and cancellations decreased marginally.

**Evidence (YEAR-2015;YEAR-2016):**

> [YEAR-2015] Yearly summary: 2015. This summary describes all 62,650 order items (20,904 orders) ordered in 2015 in the DataCo dataset, with order dates from 1 January 2015 to 31 December 2015, representing 34.7% of all order items. Of these items, 34,372 (54.9%) were delivered late, 14,597 (23.3%) were shipped in advance, 10,985 (17.5%) were shipped on time and 2,696 (4.3%) were cancelled. The late-delivery rate of 54.9% is 0.1 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.93 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 77.1% for Second Class, 95.8% for First Class and 44.6% for Same Day. Gross sales totalled 12,340,831.19, discounts 1,251,303.05, net sales 11,089,543.43 and total profit 1,318,856.90, a profit margin of 11.9% of net sales. Average profit per item was 20.46 for late deliveries and 21.77 for deliveries that were not late. 11,706 items (18.7%) were sold at a loss. The most frequent product categories were Cleats (8,915 items), Men's Footwear (7,932 items) and Women's Apparel (7,619 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2016] Yearly summary: 2016. This summary describes all 62,550 order items (20,859 orders) ordered in 2016 in the DataCo dataset, with order dates from 1 January 2016 to 31 December 2016, representing 34.7% of all order items. Of these items, 34,446 (55.1%) were delivered late, 14,199 (22.7%) were shipped in advance, 11,281 (18.0%) were shipped on time and 2,624 (4.2%) were cancelled. The late-delivery rate of 55.1% is 0.3 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.92 days and actual shipping time averaged 3.49 days, an average difference of +0.57 days. By shipping mode, late-delivery rates were 38.4% for Standard Class, 76.8% for Second Class, 95.5% for First Class and 43.2% for Same Day. Gross sales totalled 12,303,817.08, discounts 1,247,835.53, net sales 11,055,996.64 and total profit 1,310,119.07, a profit margin of 11.8% of net sales. Average profit per item was 20.46 for late deliveries and 21.54 for deliveries that were not late. 11,808 items (18.9%) were sold at a loss. The most frequent product categories were Cleats (8,994 items), Men's Footwear (8,188 items) and Women's Apparel (7,689 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A08 - Exp 3 RAG 3 - Multi-Query - Q094 (trend)

**Question:** How did our average scheduled shipping time, average actual shipping time, and the average difference of actual minus scheduled shipping time change from 2017 to 2018, keeping in mind that the 2018 data only covers January?

**Claim:** Thus, from 2017 to the January‑only 2018 sample, scheduled shipping time fell by 0.05 days, actual shipping time stayed the same, and the average difference increased by 0.05 days [ YEAR-2017 ][ YEAR-2018 ].

**Evidence (YEAR-2017;YEAR-2018):**

> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2018] Yearly summary: 2018. This summary describes all 2,123 order items (2,123 orders) ordered in 2018 in the DataCo dataset, with order dates from 1 January 2018 to 31 January 2018, representing 1.2% of all order items. Of these items, 1,195 (56.3%) were delivered late, 468 (22.0%) were shipped in advance, 374 (17.6%) were shipped on time and 86 (4.1%) were cancelled. The late-delivery rate of 56.3% is 1.5 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.89 days and actual shipping time averaged 3.50 days, an average difference of +0.61 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.1% for Second Class, 97.9% for First Class and 41.7% for Same Day. Gross sales totalled 331,650.11, discounts 33,699.93, net sales 297,952.05 and total profit 33,841.89, a profit margin of 11.4% of net sales. Average profit per item was 17.96 for late deliveries and 13.34 for deliveries that were not late. 409 items (19.3%) were sold at a loss. The most frequent product categories were Video Games (610 items), Women's Clothing (378 items) and Toys (276 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A09 - Exp 6 RAG 5 - Corrective RAG - Q064 (risk_explanation)

**Question:** What historical patterns and shipping metrics are associated with late-delivery risk for orders in the Footwear department?

**Claim:** Late‑delivery rates differed by shipping mode: 38.0% for Standard Class, 76.3% for Second Class, 95.5% for First Class, and 45.2% for Same Day.

**Evidence (DEPT-footwear):**

> [DEPT-footwear] Department summary: Footwear. This summary describes all 14,525 order items (13,009 orders) from the Footwear department in the DataCo dataset, with order dates from 1 January 2015 to 2 October 2017, representing 8.0% of all order items. Of these items, 7,949 (54.7%) were delivered late, 3,368 (23.2%) were shipped in advance, 2,574 (17.7%) were shipped on time and 634 (4.4%) were cancelled. The late-delivery rate of 54.7% is 0.1 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.93 days and actual shipping time averaged 3.49 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 38.0% for Standard Class, 76.3% for Second Class, 95.5% for First Class and 45.2% for Same Day. Gross sales totalled 4,006,498.77, discounts 407,033.10, net sales 3,599,468.85 and total profit 410,222.50, a profit margin of 11.4% of net sales. Average profit per item was 26.56 for late deliveries and 30.28 for deliveries that were not late. 2,701 items (18.6%) were sold at a loss. The most frequent product categories were Cardio Equipment (12,487 items), Electronics (1,127 items) and Boxing & MMA (423 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A10 - Exp 6 RAG 5 - Corrective RAG - Q006 (direct_factual)

**Question:** On what dates was order 39059 placed and shipped?

**Claim:** Order 39059 was placed on 24 July 2016 and shipped on 29 July 2016.

**Evidence (ORD-39059):**

> [ORD-39059] Order-level record: order 39059. Order 39059 was placed on 24 July 2016 by a Consumer segment customer and paid by TRANSFER. Order status: PENDING. It contained 1 item: 5 x O'Brien Men's Neoprene Life Vest (Indoor/Outdoor Games category, Fan Shop department) at a unit price of 49.98 with a 0% discount of 0.00, net sales 249.90 and profit 67.47. The order was shipped on 29 July 2016 by Standard Class to Salem, Oregón, United States (West of USA region, USCA market). Scheduled shipping time was 4 days and actual shipping time was 5 days, 1 day later than scheduled. Delivery status: Late delivery (late-delivery risk flag 1).

**Label:** ______  **Notes:** ______

## A11 - Exp 1 RAG 1 - Naive - Q019 (comparative)

**Question:** How do the late-delivery rates of the Western Europe and South America order regions compare?

**Claim:** Western Europe’s late‑delivery rate was 55.8%, which is higher than South America’s rate of 54.3%.

**Evidence (REG-western-europe;REG-south-america):**

> [REG-western-europe] Region summary: Western Europe. This summary describes all 27,109 order items (10,010 orders) delivered to the Western Europe region in the DataCo dataset, with order dates from 31 May 2015 to 10 November 2017, representing 15.0% of all order items. Of these items, 15,140 (55.8%) were delivered late, 6,138 (22.6%) were shipped in advance, 4,589 (16.9%) were shipped on time and 1,242 (4.6%) were cancelled. The late-delivery rate of 55.8% is 1.0 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.90 days and actual shipping time averaged 3.50 days, an average difference of +0.60 days. By shipping mode, late-delivery rates were 38.4% for Standard Class, 77.9% for Second Class, 95.2% for First Class and 47.4% for Same Day. Gross sales totalled 5,894,380.66, discounts 598,384.31, net sales 5,296,002.84 and total profit 625,446.08, a profit margin of 11.8% of net sales. Average profit per item was 22.98 for late deliveries and 23.19 for deliveries that were not late. 5,104 items (18.8%) were sold at a loss. The most frequent product categories were Cleats (3,690 items), Men's Footwear (3,242 items) and Women's Apparel (3,165 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [REG-south-america] Region summary: South America. This summary describes all 14,935 order items (4,979 orders) delivered to the South America region in the DataCo dataset, with order dates from 1 January 2015 to 17 June 2017, representing 8.3% of all order items. Of these items, 8,111 (54.3%) were delivered late, 3,476 (23.3%) were shipped in advance, 2,597 (17.4%) were shipped on time and 751 (5.0%) were cancelled. The late-delivery rate of 54.3% is 0.5 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.95 days and actual shipping time averaged 3.51 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 38.1% for Standard Class, 75.1% for Second Class, 93.2% for First Class and 51.3% for Same Day. Gross sales totalled 2,960,881.35, discounts 300,641.19, net sales 2,660,243.66 and total profit 335,154.40, a profit margin of 12.6% of net sales. Average profit per item was 21.20 for late deliveries and 23.92 for deliveries that were not late. 2,754 items (18.4%) were sold at a loss. The most frequent product categories were Cleats (2,046 items), Women's Apparel (1,890 items) and Men's Footwear (1,888 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A12 - Exp 2 RAG 2 - Hybrid - Q022 (comparative)

**Question:** How do the Health and Beauty and Pet Shop departments compare regarding the number and share of items sold at a loss, and which department has the higher value for each metric?

**Claim:** The loss‑selling share is higher in Health and Beauty (23.5% vs 21.1%).

**Evidence (DEPT-health-and-beauty;DEPT-pet-shop):**

> [DEPT-health-and-beauty] Department summary: Health and Beauty. This summary describes all 362 order items (362 orders) from the Health and Beauty department in the DataCo dataset, with order dates from 18 November 2017 to 4 January 2018, representing 0.2% of all order items. Of these items, 202 (55.8%) were delivered late, 83 (22.9%) were shipped in advance, 61 (16.9%) were shipped on time and 16 (4.4%) were cancelled. The late-delivery rate of 55.8% is 1.0 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.93 days and actual shipping time averaged 3.46 days, an average difference of +0.53 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.3% for Second Class, 92.5% for First Class and 35.7% for Same Day. Gross sales totalled 106,080.48, discounts 10,722.37, net sales 95,358.11 and total profit 9,493.63, a profit margin of 10.0% of net sales. Average profit per item was 37.50 for late deliveries and 11.99 for deliveries that were not late. 85 items (23.5%) were sold at a loss. The most frequent product categories were Health and Beauty (362 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [DEPT-pet-shop] Department summary: Pet Shop. This summary describes all 492 order items (492 orders) from the Pet Shop department in the DataCo dataset, with order dates from 29 November 2017 to 10 January 2018, representing 0.3% of all order items. Of these items, 290 (58.9%) were delivered late, 91 (18.5%) were shipped in advance, 91 (18.5%) were shipped on time and 20 (4.1%) were cancelled. The late-delivery rate of 58.9% is 4.1 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.68 days and actual shipping time averaged 3.39 days, an average difference of +0.71 days. By shipping mode, late-delivery rates were 38.2% for Standard Class, 76.5% for Second Class, 96.4% for First Class and 57.5% for Same Day. Gross sales totalled 41,524.80, discounts 4,206.50, net sales 37,318.30 and total profit 3,589.26, a profit margin of 9.6% of net sales. Average profit per item was 7.81 for late deliveries and 6.56 for deliveries that were not late. 104 items (21.1%) were sold at a loss. The most frequent product categories were Pet Supplies (492 items). By customer segment, items were 49.0% Consumer, 32.7% Corporate and 18.3% Home Office. These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A13 - Exp 4 RAG 4 - Reranking - Q096 (trend)

**Question:** How did the number and share of items sold at a loss change across the years 2015, 2016, and 2017?

**Claim:** In 2016, 11,808 items (18.9%) were sold at a loss [ YEAR-2016 ].

**Evidence (YEAR-2015;YEAR-2016;YEAR-2017):**

> [YEAR-2015] Yearly summary: 2015. This summary describes all 62,650 order items (20,904 orders) ordered in 2015 in the DataCo dataset, with order dates from 1 January 2015 to 31 December 2015, representing 34.7% of all order items. Of these items, 34,372 (54.9%) were delivered late, 14,597 (23.3%) were shipped in advance, 10,985 (17.5%) were shipped on time and 2,696 (4.3%) were cancelled. The late-delivery rate of 54.9% is 0.1 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.93 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 77.1% for Second Class, 95.8% for First Class and 44.6% for Same Day. Gross sales totalled 12,340,831.19, discounts 1,251,303.05, net sales 11,089,543.43 and total profit 1,318,856.90, a profit margin of 11.9% of net sales. Average profit per item was 20.46 for late deliveries and 21.77 for deliveries that were not late. 11,706 items (18.7%) were sold at a loss. The most frequent product categories were Cleats (8,915 items), Men's Footwear (7,932 items) and Women's Apparel (7,619 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2016] Yearly summary: 2016. This summary describes all 62,550 order items (20,859 orders) ordered in 2016 in the DataCo dataset, with order dates from 1 January 2016 to 31 December 2016, representing 34.7% of all order items. Of these items, 34,446 (55.1%) were delivered late, 14,199 (22.7%) were shipped in advance, 11,281 (18.0%) were shipped on time and 2,624 (4.2%) were cancelled. The late-delivery rate of 55.1% is 0.3 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.92 days and actual shipping time averaged 3.49 days, an average difference of +0.57 days. By shipping mode, late-delivery rates were 38.4% for Standard Class, 76.8% for Second Class, 95.5% for First Class and 43.2% for Same Day. Gross sales totalled 12,303,817.08, discounts 1,247,835.53, net sales 11,055,996.64 and total profit 1,310,119.07, a profit margin of 11.8% of net sales. Average profit per item was 20.46 for late deliveries and 21.54 for deliveries that were not late. 11,808 items (18.9%) were sold at a loss. The most frequent product categories were Cleats (8,994 items), Men's Footwear (8,188 items) and Women's Apparel (7,689 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A14 - Exp 2 RAG 2 - Hybrid - Q046 (geographic)

**Question:** How does the late-delivery rate for the South America order region compare to the dataset-wide late-delivery rate?

**Claim:** The South America region had a late‑delivery rate of 54.3%, which is 0.5 percentage points lower than the dataset‑wide late‑delivery rate of 54.8%.

**Evidence (REG-south-america):**

> [REG-south-america] Region summary: South America. This summary describes all 14,935 order items (4,979 orders) delivered to the South America region in the DataCo dataset, with order dates from 1 January 2015 to 17 June 2017, representing 8.3% of all order items. Of these items, 8,111 (54.3%) were delivered late, 3,476 (23.3%) were shipped in advance, 2,597 (17.4%) were shipped on time and 751 (5.0%) were cancelled. The late-delivery rate of 54.3% is 0.5 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.95 days and actual shipping time averaged 3.51 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 38.1% for Standard Class, 75.1% for Second Class, 93.2% for First Class and 51.3% for Same Day. Gross sales totalled 2,960,881.35, discounts 300,641.19, net sales 2,660,243.66 and total profit 335,154.40, a profit margin of 12.6% of net sales. Average profit per item was 21.20 for late deliveries and 23.92 for deliveries that were not late. 2,754 items (18.4%) were sold at a loss. The most frequent product categories were Cleats (2,046 items), Women's Apparel (1,890 items) and Men's Footwear (1,888 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A15 - Exp 4 RAG 4 - Reranking - Q013 (direct_factual)

**Question:** For order 61077, how was the order shipped and was it delivered late?

**Claim:** The delivery status is recorded as “Advance shipping” with a late‑delivery risk flag of 0, indicating it was not delivered late.

**Evidence (ORD-61077):**

> [ORD-61077] Order-level record: order 61077. Order 61077 was placed on 10 June 2017 by a Consumer segment customer and paid by DEBIT. Order status: COMPLETE. It contained 2 items: 1 x Pelican Sunstream 100 Kayak (Water Sports category, Fan Shop department) at a unit price of 199.99 with a 0% discount of 0.00, net sales 199.99 and profit 70.00; 2 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 9% discount of 10.80, net sales 109.18 and profit 52.41. Order totals: gross sales 319.97, discounts 10.80, net sales 309.17 and profit 122.41. The order was shipped on 13 June 2017 by Standard Class to Turmero, Aragua, Venezuela (South America region, LATAM market). Scheduled shipping time was 4 days and actual shipping time was 3 days, 1 day earlier than scheduled. Delivery status: Advance shipping (late-delivery risk flag 0).

**Label:** ______  **Notes:** ______

## A16 - Exp 2 RAG 2 - Hybrid - Q071 (risk_explanation)

**Question:** What patterns and shipping metrics are associated with late-delivery risk for the Discs Shop department?

**Claim:** In the Discs Shop department, 1,103 of 2,026 order items (54.4%) were delivered late, which is 0.4 percentage points lower than the dataset‑wide rate.

**Evidence (DEPT-discs-shop):**

> [DEPT-discs-shop] Department summary: Discs Shop. This summary describes all 2,026 order items (2,026 orders) from the Discs Shop department in the DataCo dataset, with order dates from 8 October 2017 to 31 January 2018, representing 1.1% of all order items. Of these items, 1,103 (54.4%) were delivered late, 469 (23.1%) were shipped in advance, 371 (18.3%) were shipped on time and 83 (4.1%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 3.01 days and actual shipping time averaged 3.56 days, an average difference of +0.55 days. By shipping mode, late-delivery rates were 39.5% for Standard Class, 76.1% for Second Class, 94.6% for First Class and 51.5% for Same Day. Gross sales totalled 228,887.73, discounts 23,213.73, net sales 205,675.90 and total profit 24,193.12, a profit margin of 11.8% of net sales. Average profit per item was 11.15 for late deliveries and 12.89 for deliveries that were not late. 399 items (19.7%) were sold at a loss. The most frequent product categories were Video Games (838 items), DVDs (483 items) and Music (434 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A17 - Exp 2 RAG 2 - Hybrid - Q036 (category_level)

**Question:** For the Apparel department, what are the average scheduled and actual shipping times, and what is the average difference of actual minus scheduled shipping time?

**Claim:** The Apparel department shows an average scheduled shipping time of 2.93 days and an average actual shipping time of 3.50 days, resulting in an average difference of +0.57 days (actual minus scheduled).

**Evidence (DEPT-apparel):**

> [DEPT-apparel] Department summary: Apparel. This summary describes all 48,998 order items (35,190 orders) from the Apparel department in the DataCo dataset, with order dates from 1 January 2015 to 31 January 2018, representing 27.1% of all order items. Of these items, 26,825 (54.7%) were delivered late, 11,180 (22.8%) were shipped in advance, 8,879 (18.1%) were shipped on time and 2,114 (4.3%) were cancelled. The late-delivery rate of 54.7% is 0.1 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.93 days and actual shipping time averaged 3.50 days, an average difference of +0.57 days. By shipping mode, late-delivery rates were 38.0% for Standard Class, 76.7% for Second Class, 95.4% for First Class and 45.0% for Same Day. Gross sales totalled 7,976,255.08, discounts 808,607.94, net sales 7,167,654.18 and total profit 881,882.93, a profit margin of 12.3% of net sales. Average profit per item was 18.05 for late deliveries and 17.94 for deliveries that were not late. 9,171 items (18.7%) were sold at a loss. The most frequent product categories were Cleats (24,551 items), Men's Footwear (22,246 items) and Children's Clothing (652 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A18 - Exp 7 RAG 6 - Hybrid + Reranking - Q023 (comparative)

**Question:** How do the order years 2017 and 2018 compare in terms of the number of order items, the number of orders, and their share of all order items?

**Claim:** In 2017 there were 53,196 order items across 21,866 orders, representing 29.5 % of all order items [ YEAR-2017 ].

**Evidence (YEAR-2017;YEAR-2018):**

> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2018] Yearly summary: 2018. This summary describes all 2,123 order items (2,123 orders) ordered in 2018 in the DataCo dataset, with order dates from 1 January 2018 to 31 January 2018, representing 1.2% of all order items. Of these items, 1,195 (56.3%) were delivered late, 468 (22.0%) were shipped in advance, 374 (17.6%) were shipped on time and 86 (4.1%) were cancelled. The late-delivery rate of 56.3% is 1.5 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.89 days and actual shipping time averaged 3.50 days, an average difference of +0.61 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.1% for Second Class, 97.9% for First Class and 41.7% for Same Day. Gross sales totalled 331,650.11, discounts 33,699.93, net sales 297,952.05 and total profit 33,841.89, a profit margin of 11.4% of net sales. Average profit per item was 17.96 for late deliveries and 13.34 for deliveries that were not late. 409 items (19.3%) were sold at a loss. The most frequent product categories were Video Games (610 items), Women's Clothing (378 items) and Toys (276 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A19 - Exp 1 RAG 1 - Naive - Q089 (trend)

**Question:** How did our net sales, total profit, and profit margin of net sales change from 2017 to 2018, considering that the data for 2018 only covers January?

**Claim:** Compared with 2017, net sales fell by 10,312,957.87, total profit fell by 1,270,243.22, and the profit margin declined by 0.9 percentage points.

**Evidence (YEAR-2017;YEAR-2018):**

> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2018] Yearly summary: 2018. This summary describes all 2,123 order items (2,123 orders) ordered in 2018 in the DataCo dataset, with order dates from 1 January 2018 to 31 January 2018, representing 1.2% of all order items. Of these items, 1,195 (56.3%) were delivered late, 468 (22.0%) were shipped in advance, 374 (17.6%) were shipped on time and 86 (4.1%) were cancelled. The late-delivery rate of 56.3% is 1.5 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.89 days and actual shipping time averaged 3.50 days, an average difference of +0.61 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.1% for Second Class, 97.9% for First Class and 41.7% for Same Day. Gross sales totalled 331,650.11, discounts 33,699.93, net sales 297,952.05 and total profit 33,841.89, a profit margin of 11.4% of net sales. Average profit per item was 17.96 for late deliveries and 13.34 for deliveries that were not late. 409 items (19.3%) were sold at a loss. The most frequent product categories were Video Games (610 items), Women's Clothing (378 items) and Toys (276 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A20 - Exp 3 RAG 3 - Multi-Query - Q020 (comparative)

**Question:** How do the Northern Europe and Caribbean order regions compare in terms of net sales, total profit, and profit margin of net sales?

**Claim:** The Caribbean region generated total profit of 171,825.64.

**Evidence (REG-northern-europe;REG-caribbean):**

> [REG-northern-europe] Region summary: Northern Europe. This summary describes all 9,792 order items (3,716 orders) delivered to the Northern Europe region in the DataCo dataset, with order dates from 31 May 2015 to 10 November 2017, representing 5.4% of all order items. Of these items, 5,292 (54.0%) were delivered late, 2,341 (23.9%) were shipped in advance, 1,775 (18.1%) were shipped on time and 384 (3.9%) were cancelled. The late-delivery rate of 54.0% is 0.8 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.96 days and actual shipping time averaged 3.50 days, an average difference of +0.55 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 76.2% for Second Class, 96.0% for First Class and 39.8% for Same Day. Gross sales totalled 2,155,830.61, discounts 216,470.73, net sales 1,939,362.41 and total profit 233,450.60, a profit margin of 12.0% of net sales. Average profit per item was 22.59 for late deliveries and 25.32 for deliveries that were not late. 1,809 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (1,298 items), Men's Footwear (1,221 items) and Women's Apparel (1,161 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [REG-caribbean] Region summary: Caribbean. This summary describes all 8,318 order items (2,806 orders) delivered to the Caribbean region in the DataCo dataset, with order dates from 1 January 2015 to 12 June 2017, representing 4.6% of all order items. Of these items, 4,415 (53.1%) were delivered late, 1,997 (24.0%) were shipped in advance, 1,539 (18.5%) were shipped on time and 367 (4.4%) were cancelled. The late-delivery rate of 53.1% is 1.7 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.96 days and actual shipping time averaged 3.51 days, an average difference of +0.55 days. By shipping mode, late-delivery rates were 35.3% for Standard Class, 78.3% for Second Class, 94.9% for First Class and 49.7% for Same Day. Gross sales totalled 1,651,019.30, discounts 169,352.55, net sales 1,481,668.67 and total profit 171,825.64, a profit margin of 11.6% of net sales. Average profit per item was 20.01 for late deliveries and 21.38 for deliveries that were not late. 1,566 items (18.8%) were sold at a loss. The most frequent product categories were Cleats (1,199 items), Men's Footwear (1,056 items) and Women's Apparel (986 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A21 - Exp 6 RAG 5 - Corrective RAG - Q051 (profit_related)

**Question:** What is the average profit per item for orders with a delivery status of Shipping canceled compared to the average profit per item across the entire dataset?

**Claim:** The five orders all have “Delivery status: Shipping canceled,” giving a combined profit of 378.88 + (‑8.56) + (‑405.91) + (‑32.41) + 238.43 = 170.43 (from , , , , ).

**Evidence (PROF-shipping-canceled):**

> [PROF-shipping-canceled] Profitability summary by delivery status: Shipping canceled. This summary describes all 7,754 order items (2,855 orders) with delivery status Shipping canceled in the DataCo dataset, with order dates from 1 January 2015 to 31 January 2018, representing 4.3% of all order items. Scheduled shipping time averaged 2.90 days and actual shipping time averaged 3.48 days, an average difference of +0.57 days. By shipping mode, these items were 59.3% Standard Class, 18.2% Second Class, 16.8% First Class and 5.7% Same Day. Gross sales totalled 1,570,305.33, discounts 160,570.08, net sales 1,409,737.29 and total profit 160,482.34, a profit margin of 11.4% of net sales. Average profit per item was 20.70, compared with 21.97 across the whole dataset. 1,489 items (19.2%) were sold at a loss. The most frequent product categories were Cleats (1,037 items), Men's Footwear (983 items) and Women's Apparel (919 items). By customer segment, items were 52.7% Consumer, 29.2% Corporate and 18.2% Home Office. The most common order statuses were SUSPECTED_FRAUD (52.4%) and CANCELED (47.6%). The average discount rate was 10.3% and the average quantity per item was 2.13. These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A22 - Exp 4 RAG 4 - Reranking - Q089 (trend)

**Question:** How did our net sales, total profit, and profit margin of net sales change from 2017 to 2018, considering that the data for 2018 only covers January?

**Claim:** In the January‑only 2018 sample net sales were 297,952.05, total profit 33,841.89, and a profit margin of 11.4 % of net sales [ YEAR-2018 ].

**Evidence (YEAR-2017;YEAR-2018):**

> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2018] Yearly summary: 2018. This summary describes all 2,123 order items (2,123 orders) ordered in 2018 in the DataCo dataset, with order dates from 1 January 2018 to 31 January 2018, representing 1.2% of all order items. Of these items, 1,195 (56.3%) were delivered late, 468 (22.0%) were shipped in advance, 374 (17.6%) were shipped on time and 86 (4.1%) were cancelled. The late-delivery rate of 56.3% is 1.5 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.89 days and actual shipping time averaged 3.50 days, an average difference of +0.61 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.1% for Second Class, 97.9% for First Class and 41.7% for Same Day. Gross sales totalled 331,650.11, discounts 33,699.93, net sales 297,952.05 and total profit 33,841.89, a profit margin of 11.4% of net sales. Average profit per item was 17.96 for late deliveries and 13.34 for deliveries that were not late. 409 items (19.3%) were sold at a loss. The most frequent product categories were Video Games (610 items), Women's Clothing (378 items) and Toys (276 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A23 - Exp 3 RAG 3 - Multi-Query - Q072 (risk_explanation)

**Question:** What historical shipping patterns and delivery metrics are associated with late-delivery risk for orders in the Fitness department?

**Claim:** Average profit per item was $18.66 for late deliveries versus $18.92 for on‑time or early deliveries.

**Evidence (DEPT-fitness):**

> [DEPT-fitness] Department summary: Fitness. This summary describes all 2,479 order items (2,437 orders) from the Fitness department in the DataCo dataset, with order dates from 1 January 2015 to 31 January 2018, representing 1.4% of all order items. Of these items, 1,377 (55.5%) were delivered late, 572 (23.1%) were shipped in advance, 425 (17.1%) were shipped on time and 105 (4.2%) were cancelled. The late-delivery rate of 55.5% is 0.7 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.92 days and actual shipping time averaged 3.51 days, an average difference of +0.58 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 78.2% for Second Class, 96.7% for First Class and 46.2% for Same Day. Gross sales totalled 397,050.89, discounts 39,893.63, net sales 357,158.26 and total profit 46,538.06, a profit margin of 13.0% of net sales. Average profit per item was 18.66 for late deliveries and 18.92 for deliveries that were not late. 438 items (17.7%) were sold at a loss. The most frequent product categories were Baseball & Softball (632 items), Hockey (614 items) and Sporting Goods (357 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A24 - Exp 7 RAG 6 - Hybrid + Reranking - Q075 (multi_condition)

**Question:** In the order records, which products were contained in the order placed in 2015 by a customer in the Home Office segment within the Europe market?

**Claim:** The Home Office‑segment order placed on 4 August 2015 in the Europe market contained the product Perfect Fitness Perfect Rip Deck (3 units).

**Evidence (ORD-14790):**

> [ORD-14790] Order-level record: order 14790. Order 14790 was placed on 4 August 2015 by a Home Office segment customer and paid by CASH. Order status: CLOSED. It contained 1 item: 3 x Perfect Fitness Perfect Rip Deck (Cleats category, Apparel department) at a unit price of 59.99 with a 15% discount of 27.00, net sales 152.97 and profit 38.24. The order was shipped on 6 August 2015 by First Class to Calais, Norte-Paso de Calais-Picardía, France (Western Europe region, Europe market). Scheduled shipping time was 1 days and actual shipping time was 2 days, 1 day later than scheduled. Delivery status: Late delivery (late-delivery risk flag 1).

**Label:** ______  **Notes:** ______

## A25 - Exp 4 RAG 4 - Reranking - Q096 (trend)

**Question:** How did the number and share of items sold at a loss change across the years 2015, 2016, and 2017?

**Claim:** the share of loss‑selling items followed the same pattern, increasing marginally before decreasing.

**Evidence (YEAR-2015;YEAR-2016;YEAR-2017):**

> [YEAR-2015] Yearly summary: 2015. This summary describes all 62,650 order items (20,904 orders) ordered in 2015 in the DataCo dataset, with order dates from 1 January 2015 to 31 December 2015, representing 34.7% of all order items. Of these items, 34,372 (54.9%) were delivered late, 14,597 (23.3%) were shipped in advance, 10,985 (17.5%) were shipped on time and 2,696 (4.3%) were cancelled. The late-delivery rate of 54.9% is 0.1 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.93 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.9% for Standard Class, 77.1% for Second Class, 95.8% for First Class and 44.6% for Same Day. Gross sales totalled 12,340,831.19, discounts 1,251,303.05, net sales 11,089,543.43 and total profit 1,318,856.90, a profit margin of 11.9% of net sales. Average profit per item was 20.46 for late deliveries and 21.77 for deliveries that were not late. 11,706 items (18.7%) were sold at a loss. The most frequent product categories were Cleats (8,915 items), Men's Footwear (7,932 items) and Women's Apparel (7,619 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2016] Yearly summary: 2016. This summary describes all 62,550 order items (20,859 orders) ordered in 2016 in the DataCo dataset, with order dates from 1 January 2016 to 31 December 2016, representing 34.7% of all order items. Of these items, 34,446 (55.1%) were delivered late, 14,199 (22.7%) were shipped in advance, 11,281 (18.0%) were shipped on time and 2,624 (4.2%) were cancelled. The late-delivery rate of 55.1% is 0.3 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.92 days and actual shipping time averaged 3.49 days, an average difference of +0.57 days. By shipping mode, late-delivery rates were 38.4% for Standard Class, 76.8% for Second Class, 95.5% for First Class and 43.2% for Same Day. Gross sales totalled 12,303,817.08, discounts 1,247,835.53, net sales 11,055,996.64 and total profit 1,310,119.07, a profit margin of 11.8% of net sales. Average profit per item was 20.46 for late deliveries and 21.54 for deliveries that were not late. 11,808 items (18.9%) were sold at a loss. The most frequent product categories were Cleats (8,994 items), Men's Footwear (8,188 items) and Women's Apparel (7,689 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A26 - Exp 2 RAG 2 - Hybrid - Q035 (category_level)

**Question:** What is the breakdown of delivery statuses, including late, advance, on time, and cancelled shipments, for the Health and Beauty department?

**Claim:** The Health and Beauty department had 362 order items in total.

**Evidence (DEPT-health-and-beauty):**

> [DEPT-health-and-beauty] Department summary: Health and Beauty. This summary describes all 362 order items (362 orders) from the Health and Beauty department in the DataCo dataset, with order dates from 18 November 2017 to 4 January 2018, representing 0.2% of all order items. Of these items, 202 (55.8%) were delivered late, 83 (22.9%) were shipped in advance, 61 (16.9%) were shipped on time and 16 (4.4%) were cancelled. The late-delivery rate of 55.8% is 1.0 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.93 days and actual shipping time averaged 3.46 days, an average difference of +0.53 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.3% for Second Class, 92.5% for First Class and 35.7% for Same Day. Gross sales totalled 106,080.48, discounts 10,722.37, net sales 95,358.11 and total profit 9,493.63, a profit margin of 10.0% of net sales. Average profit per item was 37.50 for late deliveries and 11.99 for deliveries that were not late. 85 items (23.5%) were sold at a loss. The most frequent product categories were Health and Beauty (362 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A27 - Exp 1 RAG 1 - Naive - Q094 (trend)

**Question:** How did our average scheduled shipping time, average actual shipping time, and the average difference of actual minus scheduled shipping time change from 2017 to 2018, keeping in mind that the 2018 data only covers January?

**Claim:** In 2017 the average scheduled shipping time was 2.94 days.

**Evidence (YEAR-2017;YEAR-2018):**

> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2018] Yearly summary: 2018. This summary describes all 2,123 order items (2,123 orders) ordered in 2018 in the DataCo dataset, with order dates from 1 January 2018 to 31 January 2018, representing 1.2% of all order items. Of these items, 1,195 (56.3%) were delivered late, 468 (22.0%) were shipped in advance, 374 (17.6%) were shipped on time and 86 (4.1%) were cancelled. The late-delivery rate of 56.3% is 1.5 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.89 days and actual shipping time averaged 3.50 days, an average difference of +0.61 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.1% for Second Class, 97.9% for First Class and 41.7% for Same Day. Gross sales totalled 331,650.11, discounts 33,699.93, net sales 297,952.05 and total profit 33,841.89, a profit margin of 11.4% of net sales. Average profit per item was 17.96 for late deliveries and 13.34 for deliveries that were not late. 409 items (19.3%) were sold at a loss. The most frequent product categories were Video Games (610 items), Women's Clothing (378 items) and Toys (276 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A28 - Exp 7 RAG 6 - Hybrid + Reranking - Q054 (profit_related)

**Question:** For orders with a delivery status of Advance shipping, what is the share of items by shipping mode?

**Claim:** For the Advance‑shipping delivery status, all items were shipped using Standard Class, representing 100 % of the items in that group.

**Evidence (PROF-advance-shipping):**

> [PROF-advance-shipping] Profitability summary by delivery status: Advance shipping. This summary describes all 41,592 order items (15,127 orders) with delivery status Advance shipping in the DataCo dataset, with order dates from 1 January 2015 to 31 January 2018, representing 23.0% of all order items. Scheduled shipping time averaged 4.00 days and actual shipping time averaged 2.50 days, an average difference of -1.50 days. By shipping mode, these items were 100.0% Standard Class. Gross sales totalled 8,518,007.73, discounts 861,679.42, net sales 7,656,338.67 and total profit 935,225.28, a profit margin of 12.2% of net sales. Average profit per item was 22.49, compared with 21.97 across the whole dataset. 7,772 items (18.7%) were sold at a loss. The most frequent product categories were Cleats (5,570 items), Men's Footwear (5,104 items) and Women's Apparel (4,886 items). By customer segment, items were 51.4% Consumer, 30.9% Corporate and 17.7% Home Office. The most common order statuses were COMPLETE (34.0%), PENDING_PAYMENT (23.1%) and PROCESSING (12.9%). The average discount rate was 10.2% and the average quantity per item was 2.13. By market, late-delivery rates were 0.0% for Africa, 0.0% for Europe, 0.0% for LATAM, 0.0% for Pacific Asia and 0.0% for USCA. These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A29 - Exp 1 RAG 1 - Naive - Q089 (trend)

**Question:** How did our net sales, total profit, and profit margin of net sales change from 2017 to 2018, considering that the data for 2018 only covers January?

**Claim:** In the 2018 sample (which only includes January) net sales were 297,952.05, total profit 33,841.89, and a profit margin of 11.4 % of net sales [ YEAR-2018 ].

**Evidence (YEAR-2017;YEAR-2018):**

> [YEAR-2017] Yearly summary: 2017. This summary describes all 53,196 order items (21,866 orders) ordered in 2017 in the DataCo dataset, with order dates from 1 January 2017 to 31 December 2017, representing 29.5% of all order items. Of these items, 28,964 (54.4%) were delivered late, 12,328 (23.2%) were shipped in advance, 9,556 (18.0%) were shipped on time and 2,348 (4.4%) were cancelled. The late-delivery rate of 54.4% is 0.4 percentage points lower than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.94 days and actual shipping time averaged 3.50 days, an average difference of +0.56 days. By shipping mode, late-delivery rates were 37.8% for Standard Class, 75.9% for Second Class, 94.5% for First Class and 50.2% for Same Day. Gross sales totalled 11,808,435.93, discounts 1,197,539.89, net sales 10,610,909.92 and total profit 1,304,085.11, a profit margin of 12.3% of net sales. Average profit per item was 24.53 for late deliveries and 24.49 for deliveries that were not late. 9,861 items (18.5%) were sold at a loss. The most frequent product categories were Cleats (6,642 items), Men's Footwear (6,126 items) and Women's Apparel (5,727 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.
> [YEAR-2018] Yearly summary: 2018. This summary describes all 2,123 order items (2,123 orders) ordered in 2018 in the DataCo dataset, with order dates from 1 January 2018 to 31 January 2018, representing 1.2% of all order items. Of these items, 1,195 (56.3%) were delivered late, 468 (22.0%) were shipped in advance, 374 (17.6%) were shipped on time and 86 (4.1%) were cancelled. The late-delivery rate of 56.3% is 1.5 percentage points higher than the dataset-wide rate of 54.8%. Scheduled shipping time averaged 2.89 days and actual shipping time averaged 3.50 days, an average difference of +0.61 days. By shipping mode, late-delivery rates were 39.1% for Standard Class, 77.1% for Second Class, 97.9% for First Class and 41.7% for Same Day. Gross sales totalled 331,650.11, discounts 33,699.93, net sales 297,952.05 and total profit 33,841.89, a profit margin of 11.4% of net sales. Average profit per item was 17.96 for late deliveries and 13.34 for deliveries that were not late. 409 items (19.3%) were sold at a loss. The most frequent product categories were Video Games (610 items), Women's Clothing (378 items) and Toys (276 items). These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______

## A30 - Exp 6 RAG 5 - Corrective RAG - Q052 (profit_related)

**Question:** For orders with a delivery status of Advance shipping, what is the number and share of items that were sold at a loss?

**Claim:** 7,772 items, or 18.7% of the items with an Advance‑shipping delivery status, were sold at a loss.

**Evidence (PROF-advance-shipping):**

> [PROF-advance-shipping] Profitability summary by delivery status: Advance shipping. This summary describes all 41,592 order items (15,127 orders) with delivery status Advance shipping in the DataCo dataset, with order dates from 1 January 2015 to 31 January 2018, representing 23.0% of all order items. Scheduled shipping time averaged 4.00 days and actual shipping time averaged 2.50 days, an average difference of -1.50 days. By shipping mode, these items were 100.0% Standard Class. Gross sales totalled 8,518,007.73, discounts 861,679.42, net sales 7,656,338.67 and total profit 935,225.28, a profit margin of 12.2% of net sales. Average profit per item was 22.49, compared with 21.97 across the whole dataset. 7,772 items (18.7%) were sold at a loss. The most frequent product categories were Cleats (5,570 items), Men's Footwear (5,104 items) and Women's Apparel (4,886 items). By customer segment, items were 51.4% Consumer, 30.9% Corporate and 17.7% Home Office. The most common order statuses were COMPLETE (34.0%), PENDING_PAYMENT (23.1%) and PROCESSING (12.9%). The average discount rate was 10.2% and the average quantity per item was 2.13. By market, late-delivery rates were 0.0% for Africa, 0.0% for Europe, 0.0% for LATAM, 0.0% for Pacific Asia and 0.0% for USCA. These figures describe observed patterns in the DataCo data and do not by themselves establish the cause of late deliveries.

**Label:** ______  **Notes:** ______
