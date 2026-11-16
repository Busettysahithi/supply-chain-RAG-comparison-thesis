# Exp 1 run 20261004-021253-eval-120q-groq-20d6c877cfed

- split: eval, questions: Q001, Q002, Q003, Q004, Q005, Q006, Q007, Q008, Q009, Q010, Q011, Q012, Q013, Q014, Q015, Q016, Q017, Q018, Q019, Q020, Q021, Q022, Q023, Q024, Q025, Q026, Q027, Q028, Q029, Q030, Q031, Q032, Q033, Q034, Q035, Q036, Q037, Q038, Q039, Q040, Q041, Q042, Q043, Q044, Q045, Q046, Q047, Q048, Q049, Q050, Q051, Q052, Q053, Q054, Q055, Q056, Q057, Q058, Q059, Q060, Q061, Q062, Q063, Q064, Q065, Q066, Q067, Q068, Q069, Q070, Q071, Q072, Q073, Q074, Q075, Q076, Q077, Q078, Q079, Q080, Q081, Q082, Q083, Q084, Q085, Q086, Q087, Q088, Q089, Q090, Q091, Q092, Q093, Q094, Q095, Q096, Q097, Q098, Q099, Q100, Q101, Q102, Q103, Q104, Q105, Q106, Q107, Q108, Q109, Q110, Q111, Q112, Q113, Q114, Q115, Q116, Q117, Q118, Q119, Q120
- conditions: RAG 1 - Naive, RAG 2 - Hybrid, RAG 3 - Multi-Query, RAG 4 - Reranking, Baseline - no retrieval, RAG 5 - Corrective RAG, RAG 6 - Hybrid + Reranking
- generator: GPT-OSS 120B via Groq
- embedding: e5-base-v2, reranker: cross-encoder/ms-marco-MiniLM-L-6-v2, k=5
- RAGAS: yes (non-LLM metrics + NLI faithfulness, no LLM judge)

## Summary by condition (means)

| condition_label                  |   correct |   answer_correctness |   num_precision |   num_recall |   citation_validity |   citation_support |   evidence_hit |   evidence_recall |   refused |   faithfulness |   grounded_faithfulness |   answer_relevancy |   context_precision |   context_recall |   latency_retrieval_ms |   latency_expansion_ms |   latency_generation_ms |   latency_total_ms |   tokens_total |
|:---------------------------------|----------:|---------------------:|----------------:|-------------:|--------------------:|-------------------:|---------------:|------------------:|----------:|---------------:|------------------------:|-------------------:|--------------------:|-----------------:|-----------------------:|-----------------------:|------------------------:|-------------------:|---------------:|
| Exp 1 RAG 1 - Naive              |     0.7   |                0.632 |           0.965 |        0.768 |                   1 |              0.997 |          0.865 |             0.859 |     0.35  |          0.879 |                   0.872 |              0.696 |               0.231 |            0.859 |                 71.578 |                  0     |                1023.34  |           1113.93  |       2473.74  |
| Exp 2 RAG 2 - Hybrid             |     0.75  |                0.653 |           0.979 |        0.752 |                   1 |              0.981 |          0.958 |             0.9   |     0.333 |          0.92  |                   0.912 |              0.712 |               0.225 |            0.9   |                 71.241 |                  0     |                1034.47  |           1145.58  |       2358.17  |
| Exp 3 RAG 3 - Multi-Query        |     0.733 |                0.68  |           0.96  |        0.811 |                   1 |              0.985 |          0.896 |             0.896 |     0.3   |          0.864 |                   0.86  |              0.75  |               0.24  |            0.896 |                271.189 |                891.57  |                1062.56  |           2258.97  |       3060.16  |
| Exp 4 RAG 4 - Reranking          |     0.717 |                0.634 |           0.98  |        0.746 |                   1 |              0.993 |          0.917 |             0.885 |     0.358 |          0.91  |                   0.906 |              0.695 |               0.229 |            0.885 |                 71.431 |                  0     |                1684.86  |           3693.36  |       2482.13  |
| Exp 5 Baseline - no retrieval    |     0.2   |                0     |         nan     |        0     |                 nan |            nan     |        nan     |           nan     |     1     |        nan     |                   1     |              0     |             nan     |          nan     |                  0     |                  0     |                 931.963 |            936.494 |        419.525 |
| Exp 6 RAG 5 - Corrective RAG     |     0.783 |                0.733 |           0.957 |        0.85  |                   1 |              0.985 |          0.979 |             0.979 |     0.267 |          0.814 |                   0.803 |              0.804 |               0.75  |            0.979 |                100.499 |                260.277 |                1295.34  |           4880.83  |       7904.02  |
| Exp 7 RAG 6 - Hybrid + Reranking |     0.733 |                0.685 |           0.974 |        0.799 |                   1 |              0.98  |          0.969 |             0.933 |     0.3   |          0.859 |                   0.855 |              0.748 |               0.238 |            0.933 |                 79.541 |                  0     |                1295.15  |           3240.9   |       2420.18  |

## Per question

- [Q001](per_question/Q001.md) (direct_factual): For order 7329, what was the shipping mode, the scheduled and actual shipping times, and the final delivery status?
- [Q002](per_question/Q002.md) (direct_factual): What are the net sales and profit for order 36609?
- [Q003](per_question/Q003.md) (direct_factual): Where was order 30973 delivered, including the destination, region, and market?
- [Q004](per_question/Q004.md) (direct_factual): Which products were included in order 73123?
- [Q005](per_question/Q005.md) (direct_factual): What was the discount rate and discount amount applied to order 59937?
- [Q006](per_question/Q006.md) (direct_factual): On what dates was order 39059 placed and shipped?
- [Q007](per_question/Q007.md) (direct_factual): What are the order status, payment type, and customer segment associated with order 67843?
- [Q008](per_question/Q008.md) (direct_factual): What are the net sales and profit for order 65623?
- [Q009](per_question/Q009.md) (direct_factual): What are the net sales and profit recorded for order 67597?
- [Q010](per_question/Q010.md) (direct_factual): Which products were included in order 26276?
- [Q011](per_question/Q011.md) (direct_factual): On what dates was order 55082 placed and shipped?
- [Q012](per_question/Q012.md) (direct_factual): What is the order status, payment type, and customer segment for order 49650?
- [Q013](per_question/Q013.md) (direct_factual): For order 61077, how was the order shipped and was it delivered late?
- [Q014](per_question/Q014.md) (comparative): How do the late-delivery rates for the Consumer and Corporate customer segments compare, and what are their respective rates?
- [Q015](per_question/Q015.md) (comparative): How do the Footwear and Technology departments compare in terms of net sales, total profit, and profit margin of net sales?
- [Q016](per_question/Q016.md) (comparative): How do the Consumer and Home Office customer segments compare regarding their average scheduled shipping time, average actual shipping time, and the average difference between actual and scheduled shipping times?
- [Q017](per_question/Q017.md) (comparative): How do the LATAM and Pacific Asia markets compare in terms of the number and percentage share of items sold at a loss?
- [Q018](per_question/Q018.md) (comparative): How do the Discs Shop and Fitness departments compare regarding their number of order items, number of orders, and their share of all order items?
- [Q019](per_question/Q019.md) (comparative): How do the late-delivery rates of the Western Europe and South America order regions compare?
- [Q020](per_question/Q020.md) (comparative): How do the Northern Europe and Caribbean order regions compare in terms of net sales, total profit, and profit margin of net sales?
- [Q021](per_question/Q021.md) (comparative): How do the Water Sports and Camping & Hiking product categories compare in terms of their average scheduled shipping times, average actual shipping times, and the average difference between actual and scheduled shipping times?
- [Q022](per_question/Q022.md) (comparative): How do the Health and Beauty and Pet Shop departments compare regarding the number and share of items sold at a loss, and which department has the higher value for each metric?
- [Q023](per_question/Q023.md) (comparative): How do the order years 2017 and 2018 compare in terms of the number of order items, the number of orders, and their share of all order items?
- [Q024](per_question/Q024.md) (comparative): How do the late-delivery rates for the South America and Southeast Asia order regions compare to each other?
- [Q025](per_question/Q025.md) (comparative): How do the Fan Shop and Pet Shop departments compare in terms of net sales, total profit, and profit margin of net sales?
- [Q026](per_question/Q026.md) (comparative): How do the average scheduled and actual shipping times, as well as their differences, compare between the South America and Caribbean order regions?
- [Q027](per_question/Q027.md) (category_level): What are the late-delivery rates across the different shipping modes for the Men's Footwear product category?
- [Q028](per_question/Q028.md) (category_level): Which are the most frequent products ordered within the Accessories product category?
- [Q029](per_question/Q029.md) (category_level): Which are the most frequent products ordered within the Electronics product category?
- [Q030](per_question/Q030.md) (category_level): What is the late-delivery rate for the Shop By Sport product category, and how does it compare to the dataset-wide late-delivery rate?
- [Q031](per_question/Q031.md) (category_level): For the Indoor/Outdoor Games product category, what are the average scheduled and actual shipping times, and what is the average difference between them?
- [Q032](per_question/Q032.md) (category_level): What are the late-delivery rates for each shipping mode within the Golf department?
- [Q033](per_question/Q033.md) (category_level): What is the late-delivery rate for the Outdoors department, and how does it compare to the dataset-wide late-delivery rate?
- [Q034](per_question/Q034.md) (category_level): What is the late-delivery rate for the Camping & Hiking product category, and how does it compare to the dataset-wide late-delivery rate?
- [Q035](per_question/Q035.md) (category_level): What is the breakdown of delivery statuses, including late, advance, on time, and cancelled shipments, for the Health and Beauty department?
- [Q036](per_question/Q036.md) (category_level): For the Apparel department, what are the average scheduled and actual shipping times, and what is the average difference of actual minus scheduled shipping time?
- [Q037](per_question/Q037.md) (category_level): What are the net sales, total profit, and profit margin of net sales for the Water Sports product category?
- [Q038](per_question/Q038.md) (geographic): For the Europe market, what are the average scheduled and actual shipping times, and what is the average difference of actual minus scheduled shipping time?
- [Q039](per_question/Q039.md) (geographic): For the Africa market, what is the total number of items sold at a loss and what is their percentage share of the total items sold?
- [Q040](per_question/Q040.md) (geographic): For the Western Europe order region, what are the average scheduled and actual shipping times, and what is the average difference between them?
- [Q041](per_question/Q041.md) (geographic): Can you provide the breakdown of delivery statuses, including late, advance, on-time, and cancelled shipments, for the Oceania order region?
- [Q042](per_question/Q042.md) (geographic): For our operations in the Southeast Asia order region, how many items were sold at a loss, and what percentage of the total does this represent?
- [Q043](per_question/Q043.md) (geographic): For our Pacific Asia market, what are the total number and percentage share of items that were sold at a loss?
- [Q044](per_question/Q044.md) (geographic): Can you provide the breakdown of delivery statuses, including late, advance, on time, and cancelled shipments, for the Caribbean order region?
- [Q045](per_question/Q045.md) (geographic): As we evaluate our regional performance, what were the net sales, total profit, and profit margin of net sales for the USCA market?
- [Q046](per_question/Q046.md) (geographic): How does the late-delivery rate for the South America order region compare to the dataset-wide late-delivery rate?
- [Q047](per_question/Q047.md) (geographic): What are the top three most frequent product categories for the LATAM market?
- [Q048](per_question/Q048.md) (geographic): For the Southern Europe order region, what are the average scheduled and actual shipping times, and what is the average difference between them?
- [Q049](per_question/Q049.md) (profit_related): For shipments with a delivery status of Shipping on time, what is the total number and percentage share of items that were sold at a loss?
- [Q050](per_question/Q050.md) (profit_related): What are the gross sales, discounts, and net sales associated with orders that have a delivery status of Late delivery?
- [Q051](per_question/Q051.md) (profit_related): What is the average profit per item for orders with a delivery status of Shipping canceled compared to the average profit per item across the entire dataset?
- [Q052](per_question/Q052.md) (profit_related): For orders with a delivery status of Advance shipping, what is the number and share of items that were sold at a loss?
- [Q053](per_question/Q053.md) (profit_related): For orders with a delivery status of Shipping on time, what is the share of items shipped by each shipping mode?
- [Q054](per_question/Q054.md) (profit_related): For orders with a delivery status of Advance shipping, what is the share of items by shipping mode?
- [Q055](per_question/Q055.md) (profit_related): What are the gross sales, discounts, and net sales for orders with a delivery status of Shipping canceled?
- [Q056](per_question/Q056.md) (profit_related): Could you provide the breakdown of the share of items shipped by each shipping mode for orders with a delivery status of Late delivery?
- [Q057](per_question/Q057.md) (profit_related): Was order 38238 profitable, and what were its net sales and profit across all items?
- [Q058](per_question/Q058.md) (profit_related): Was order 59937 profitable, and what were its net sales and profit?
- [Q059](per_question/Q059.md) (profit_related): Was order 36609 profitable, and what were its net sales and profit across all items?
- [Q060](per_question/Q060.md) (risk_explanation): What patterns and metrics are associated with late-delivery risk for the Corporate customer segment?
- [Q061](per_question/Q061.md) (risk_explanation): What historical patterns and shipping time metrics are associated with late-delivery risk for the Women's Apparel product category?
- [Q062](per_question/Q062.md) (risk_explanation): What patterns are associated with late-delivery risk for the Apparel department in our shipping data?
- [Q063](per_question/Q063.md) (risk_explanation): What patterns and metrics are associated with late-delivery risk for orders in the Caribbean region?
- [Q064](per_question/Q064.md) (risk_explanation): What historical patterns and shipping metrics are associated with late-delivery risk for orders in the Footwear department?
- [Q065](per_question/Q065.md) (risk_explanation): What shipping patterns and metrics are associated with late-delivery risk for the Outdoors department?
- [Q066](per_question/Q066.md) (risk_explanation): What historical patterns and shipping time metrics are associated with late-delivery risk for orders in the Oceania region?
- [Q067](per_question/Q067.md) (risk_explanation): What patterns and shipping metrics are associated with late-delivery risk in the USCA market?
- [Q068](per_question/Q068.md) (risk_explanation): What historical patterns and shipping time metrics are associated with late-delivery risk for the Health and Beauty department?
- [Q069](per_question/Q069.md) (risk_explanation): What patterns and metrics are associated with late-delivery risk for the Golf department?
- [Q070](per_question/Q070.md) (risk_explanation): What shipping patterns and delivery metrics are associated with late-delivery risk for the Southern Europe order region?
- [Q071](per_question/Q071.md) (risk_explanation): What patterns and shipping metrics are associated with late-delivery risk for the Discs Shop department?
- [Q072](per_question/Q072.md) (risk_explanation): What historical shipping patterns and delivery metrics are associated with late-delivery risk for orders in the Fitness department?
- [Q073](per_question/Q073.md) (multi_condition): In the order records, what are the net sales and profit for the order with a shipping mode of Standard Class and a destination country of Nicaragua?
- [Q074](per_question/Q074.md) (multi_condition): In the order records, for the order with a shipping mode of Second Class and a destination country of the United States, what were the scheduled and actual shipping times, and what was its delivery status?
- [Q075](per_question/Q075.md) (multi_condition): In the order records, which products were contained in the order placed in 2015 by a customer in the Home Office segment within the Europe market?
- [Q076](per_question/Q076.md) (multi_condition): In the order records, for the order with a payment type of PAYMENT and a destination region of US Center, when was the order placed and when was it shipped?
- [Q077](per_question/Q077.md) (multi_condition): In the order records, what are the net sales and profit for the order that has a delivery status of Late delivery, a shipping mode of Same Day, and is in the Pacific Asia market?
- [Q078](per_question/Q078.md) (multi_condition): In the order records, for the order shipped via Standard Class to the Netherlands, what were the scheduled and actual shipping times, and what was its delivery status?
- [Q079](per_question/Q079.md) (multi_condition): In the order records, which products were included in the order that had a shipping mode of Second Class and a destination country of United Kingdom?
- [Q080](per_question/Q080.md) (multi_condition): What is the late-delivery rate for orders shipped to Northern Europe via First Class shipping?
- [Q081](per_question/Q081.md) (multi_condition): For orders placed in the year 2016 that utilized the Standard Class shipping mode, what was the observed late-delivery rate?
- [Q082](per_question/Q082.md) (multi_condition): What is the late-delivery rate for orders placed in 2017 that had a shipping mode of Same Day?
- [Q083](per_question/Q083.md) (multi_condition): What is the late-delivery rate for items in the Women's Apparel product category that are shipped via First Class?
- [Q084](per_question/Q084.md) (multi_condition): What is the late-delivery rate for shipments where the order region is the Caribbean and the shipping mode is Same Day?
- [Q085](per_question/Q085.md) (multi_condition): What is the late-delivery rate for items in the Shop By Sport product category that are shipped using the Second Class shipping mode?
- [Q086](per_question/Q086.md) (trend): How did the breakdown of delivery statuses, including late delivery, advance shipping, shipping on time, and shipping canceled, change from 2015 to 2016?
- [Q087](per_question/Q087.md) (trend): How did the number of order items, the number of orders, and their share of all order items change across the years 2015, 2016, and 2017?
- [Q088](per_question/Q088.md) (trend): How did the late-delivery rate change between the years 2015 and 2017?
- [Q089](per_question/Q089.md) (trend): How did our net sales, total profit, and profit margin of net sales change from 2017 to 2018, considering that the data for 2018 only covers January?
- [Q090](per_question/Q090.md) (trend): How did the average scheduled shipping time, average actual shipping time, and the average difference of actual minus scheduled shipping time change across the years 2015, 2016, and 2017?
- [Q091](per_question/Q091.md) (trend): How did the breakdown of delivery statuses—specifically late delivery, advance shipping, shipping on time, and shipping canceled—change from 2017 to 2018, keeping in mind that the data for 2018 only covers January?
- [Q092](per_question/Q092.md) (trend): How did our net sales, total profit, and profit margin of net sales change from 2015 to 2016?
- [Q093](per_question/Q093.md) (trend): How did the late-delivery rate change across the years 2015, 2016, 2017, and 2018 (noting that 2018 covers January only), and what were the specific rates for each year?
- [Q094](per_question/Q094.md) (trend): How did our average scheduled shipping time, average actual shipping time, and the average difference of actual minus scheduled shipping time change from 2017 to 2018, keeping in mind that the 2018 data only covers January?
- [Q095](per_question/Q095.md) (trend): How did the late-delivery rate change from 2017 to 2018, noting that the data for 2018 only covers January?
- [Q096](per_question/Q096.md) (trend): How did the number and share of items sold at a loss change across the years 2015, 2016, and 2017?
- [Q097](per_question/Q097.md) (unanswerable): What is the name of the carrier or courier company responsible for delivering order 3444?
- [Q098](per_question/Q098.md) (unanswerable): What is the age of the customer who placed order 61396?
- [Q099](per_question/Q099.md) (unanswerable): What is the average number of delivery attempts recorded for shipments bound for the Oceania region?
- [Q100](per_question/Q100.md) (unanswerable): What were the weather conditions on the delivery date for our shipments to the Caribbean region?
- [Q101](per_question/Q101.md) (unanswerable): What was the total fuel cost of the shipment for the Southern Europe region?
- [Q102](per_question/Q102.md) (unanswerable): What is the average customer satisfaction rating or review score for the Cleats category?
- [Q103](per_question/Q103.md) (unanswerable): Could you please provide the name of the delivery driver assigned to order 30973?
- [Q104](per_question/Q104.md) (unanswerable): What was the warehouse stock level before shipment for order 35580?
- [Q105](per_question/Q105.md) (unanswerable): Could you provide the parcel tracking number for the Central America region?
- [Q106](per_question/Q106.md) (unanswerable): What is the supplier lead time for order 28444?
- [Q107](per_question/Q107.md) (unanswerable): What are the average CO2 emissions of the delivery for shipments sent via the Second Class shipping mode?
- [Q108](per_question/Q108.md) (unanswerable): What is the package weight for order 13052?
- [Q109](per_question/Q109.md) (unanswerable): Could you please provide the current delivery status and the shipping mode used for order 48080?
- [Q110](per_question/Q110.md) (unanswerable): Could you please provide the current delivery status and the selected shipping mode for order 32692?
- [Q111](per_question/Q111.md) (unanswerable): Could you provide the current delivery status and the selected shipping mode for order 69613?
- [Q112](per_question/Q112.md) (unanswerable): Could you provide the current delivery status and the selected shipping mode for order 57976?
- [Q113](per_question/Q113.md) (unanswerable): What is the current late-delivery rate for region Central Africa?
- [Q114](per_question/Q114.md) (unanswerable): What is the current late-delivery rate for the region Eastern Asia?
- [Q115](per_question/Q115.md) (unanswerable): What is the current late-delivery rate for shipments bound for the region Eastern Europe?
- [Q116](per_question/Q116.md) (unanswerable): What is the total profit generated by the Men's Golf Clubs product category?
- [Q117](per_question/Q117.md) (unanswerable): What is the total profit generated by the product category CDs?
- [Q118](per_question/Q118.md) (unanswerable): What is the total profit recorded for the product category Fitness Accessories?
- [Q119](per_question/Q119.md) (unanswerable): What is the average actual shipping time for orders sent to our destination country Barbados?
- [Q120](per_question/Q120.md) (unanswerable): Could you provide the average actual shipping time for shipments sent to the destination country Kyrgyzstan?