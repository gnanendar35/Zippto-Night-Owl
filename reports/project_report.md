# ZIPPTO NIGHT OWL
## Night Operations — Business & Unit Economics Analysis

**Project:** Data Analyst — Business Analysis
**Technology:** Python, Pandas, SQL, SQLite, Streamlit, Plotly

---

## 1. Executive Summary

Zippto Night Owl is a business analytics project evaluating the operational and financial performance of late-night food delivery operations.

The analysis focuses on orders placed between 00:00 and 03:59  IST, comparing night operations with daytime operations after the night-delivery launch.

The findings reveal an important business challenge: night orders have a better on-time delivery rate and strong customer repeat behaviour, but the current night operation generates negative contribution margin per order.

The analysis recommends improving night order economics through better store allocation, rider utilization, demand forecasting, and targeted promotions.

## 2. Business Problem

The business needs to understand whether expanding late-night delivery operations is financially sustainable.

Key questions include:

- How much demand comes from night operations?
- Are night orders profitable?
- Which cities perform poorly?
- Are night customers returning?
- Are refunds higher during night operations?
- Does free delivery improve night-order frequency?

## 3. Dataset Overview

The project uses the following datasets:

| Dataset | Purpose |
|---|---|
| orders.csv | Order transactions and delivery information |
| customers.csv | Customer information |
| stores.csv | Store information |
| riders.csv | Rider information |
| experiment_assignment.csv | Free-delivery experiment groups |
| cost_sheet.json | Business cost assumptions |
| cost_rider_by_hour.csv | Hourly rider costs |
| questions.md | Business questions and definitions |

The raw dataset contains approximately 340,000 order records across 16 weeks.

## 4. Data Cleaning and Preparation

The raw data contained duplicate records, inconsistent city names, mixed timestamp formats, test orders, and separate refund records.

Cleaning activities:

- Removed 3,702 extra duplicate order rows.
- Excluded 900 unique test orders.
- Normalized city spellings.
- Standardized timestamps into IST.
- Handled UTC timestamps from legacy POS records.
- Separated refunds from regular orders.
- Validated refund-to-order relationships.
- Loaded cleaned data into SQLite.

### Cleaning results

| Metric | Result |
|---|---:|
| Raw rows | 340,249 |
| Unique order IDs | 336,547 |
| Duplicate groups | 3,702 |
| Extra duplicate rows removed | 3,702 |
| Raw test rows | 917 |
| Unique test orders excluded | 900 |
| Final cleaned business orders | 335,647 |
| Delivered orders | 316,981 |
| Refund records | 10,005 |
| Cancelled orders | 8,661 |
| Matched refunds | 10,005 |
| Unmatched refunds | 0 |

## 5. Business Definitions

- Night orders: orders placed from 00:00 to 03:59 IST.
- Day orders: all other hours.
- Launch date: 28 September 2026, 00:00 IST.
- Analysis population: cleaned delivered orders, except where a question explicitly requires a different population.
- Net GMV: delivered GMV plus linked negative refund GMV.
- On-time delivery: delivered minutes less than or equal to promised minutes.

## 6. Analysis of the 12 Business Questions

### Q1. Total delivered orders

**316,981 delivered orders** after cleaning across all 16 weeks.

### Q2. Net GMV by city since launch

| Rank | City | Net GMV |
|---:|---|---:|
| 1 | Bengaluru | ₹32,123,771.74 |
| 2 | Mumbai | ₹29,164,027.49 |
| 3 | Gurugram | ₹17,017,372.66 |
| 4 | Hyderabad | ₹16,815,852.52 |

Net GMV is calculated as delivered GMV plus refunds linked to the original delivered orders.

### Q3. Night order share

| Period | Orders | Share |
|---|---:|---:|
| Night | 29,343 | 16.89% |
| Day | 144,383 | 83.11% |

Night operations account for 16.89% of delivered orders since launch.

### Q4. Average order value

| Period | GMV | AOV |
|---|---:|---:|
| Night | ₹13,940,154.26 | ₹475.08 |
| Day | ₹83,063,651.18 | ₹575.30 |

Night average order value is lower than daytime AOV.

### Q5. On-time delivery performance

| Period | On-time orders | On-time rate |
|---|---:|---:|
| Night | 23,566 | 80.31% |
| Day | 96,136 | 66.58% |

Night deliveries perform better on on-time percentage by 13.73 percentage points.

### Q6. Contribution margin per order

Contribution margin includes net revenue after discounts, rider costs, packaging costs, and night store fixed costs. Store-night costs include enabled store-nights with zero orders.

| Metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Net revenue | ₹3,336,581.57 | ₹20,067,264.76 |
| Rider cost | ₹1,701,894.00 | ₹5,026,270.00 |
| Packaging cost | ₹205,401.00 | ₹1,010,681.00 |
| Night fixed store cost | ₹2,097,600.00 | ₹0 |
| Total contribution | -₹668,313.43 | ₹14,030,313.76 |
| Contribution per order | **-₹22.78** | **₹97.17** |

Night operations currently generate negative contribution per order, while daytime operations are profitable.

### Q7. City with the most negative night contribution per order

| City | Night contribution per order |
|---|---:|
| Hyderabad | -₹53.96 |
| Gurugram | -₹52.41 |
| Mumbai | -₹10.43 |
| Bengaluru | -₹2.68 |

Hyderabad has the most negative night contribution per order.

### Q8. Night repeat customer rate

| Metric | Customers |
|---|---:|
| Customers with at least one night order | 8,968 |
| Customers with two or more night orders | 7,687 |
| Customers with exactly one night order | 1,281 |

Night repeat rate: **85.72%**.

### Q9. Refund rate by period

Refund rate is calculated using refunded GMV as a percentage of original positive GMV, classified by the original order's timestamp.

| Period | Refunded GMV | Delivered GMV | Refund rate |
|---|---:|---:|---:|
| Night | ₹378,998.28 | ₹13,940,154.26 | 2.72% |
| Day | ₹1,503,782.75 | ₹83,063,651.18 | 1.81% |

Night operations have a higher refund rate by 0.91 percentage points.
### Q10. Duplicate order rows removed

**3,702 extra duplicate rows** were removed during data cleaning.

### Q11. Raw UTC timestamp records

**102,224 raw rows** contained UTC-stamped timestamps from the legacy POS source system.

### Q12. Free-delivery experiment

| Group | Assigned users | Night orders | Orders per user |
|---|---:|---:|---:|
| Free delivery | 21,098 | 15,754 | 0.746706 |
| Control | 20,902 | 13,589 | 0.650129 |

Percentage lift: **14.85%**.

The free-delivery group recorded a higher night-order frequency per assigned user.

## 7. Key Business Insights

1. Night demand contributes 16.89% of delivered orders since launch.
2. Night AOV is lower than daytime AOV.
3. Night delivery punctuality is better than daytime performance.
4. Night contribution margin is negative at ₹22.78 per order.
5. Hyderabad and Gurugram are the weakest cities by night contribution per order.
6. Night customers show strong repeat behaviour at 85.72%.
7. Night refund rate is higher than the daytime refund rate.
8. Free delivery is associated with a 14.85% lift in night orders per assigned user.

## 8. Business Recommendations

- Review night store fixed costs and evaluate store-level operating hours.
- Improve rider allocation based on hourly demand.
- Prioritize profitability improvements in Hyderabad and Gurugram.
- Investigate causes of night refunds and delivery issues.
- Use targeted free-delivery offers while monitoring incremental contribution.
- Increase average order value through bundles and minimum-order incentives.
- Monitor contribution margin per order before expanding night operations.

## 9. Technology Stack

| Technology | Usage |
|---|---|
| Python | Data processing and analysis |
| Pandas | Cleaning and analytical transformations |
| SQL | Business queries and aggregations |
| SQLite | Structured data storage |
| Streamlit | Interactive dashboard |
| Plotly | Interactive visualizations |

## 10. Dashboard

The interactive dashboard includes:

1. Executive Overview
2. Night vs Day
3. City Economics
4. Customers & Refunds
5. Experiment Analysis

The dashboard presents operational KPIs, financial performance, customer behaviour, city comparisons, and experiment results.

## 11. Conclusion

The analysis shows that night delivery has meaningful demand, better on-time performance, and strong customer repeat behaviour. However, the current cost structure makes night operations financially unprofitable.

The business should focus on improving store utilization, rider efficiency, customer order value, and refund performance before expanding night operations further.

The project demonstrates an end-to-end analytics workflow covering data cleaning, SQL analysis, unit economics, experimentation, and interactive business reporting.

---

**Project:** Zippto Night Owl
**Tools:** Python | Pandas | SQL | SQLite | Streamlit | Plotly

# CFO MEMO – ZIPPTО NIGHT OWL

**To:** Chief Financial Officer (CFO)  
**From:** Gnanendar Reddy, Data Analyst (Project Author)  
**Subject:** Financial Performance and Recommendations for Night Delivery Operations

## 1. Executive Summary

Our analysis shows that night delivery has strong customer demand and repeat behaviour. However, the current night operations are financially unprofitable.

Night orders contribute 16.89% of total delivered orders, but the operation records a negative contribution of ₹22.78 per order. We recommend improving operational efficiency before expanding night delivery.

## 2. Night Operations – Financial Performance

| Metric | Night Performance |
|---|---:|
| Delivered Orders | 29,343 |
| Share of Delivered Orders | 16.89% |
| Average Order Value (AOV) | ₹475.08 |
| On-Time Delivery Rate | 80.31% |
| Net Revenue | ₹33,36,581.57 |
| Rider Cost | ₹17,01,894 |
| Packaging Cost | ₹2,05,401 |
| Fixed Store Cost | ₹20,97,600 |
| Total Contribution | -₹6,68,313.43 |
| Contribution per Order | -₹22.78 |
| Repeat Customer Rate | 85.72% |
| Refund Rate | 2.72% |

## 3. Key Business Concerns

**Negative Contribution:** Night operations currently lose ₹22.78 per delivered order. The cost structure needs improvement.

**City-Level Profitability:** Hyderabad (-₹53.96 per order) and Gurugram (-₹52.41 per order) show particularly weak contribution.

**Lower Average Order Value:** Night AOV is ₹475.08 compared with ₹575.30 during the day.

**Refund Rate:** Night refunds are 2.72%, compared with 1.81% during the day.

**Customer Retention:** The 85.72% night repeat customer rate indicates strong customer engagement and an opportunity to improve profitability.

## 4. Recommended Actions

1. **Improve Store Utilisation:** Review stores with low night order volumes and optimise operating hours.
2. **Optimise Rider Allocation:** Match rider availability with hourly demand to reduce delivery costs.
3. **Focus on Weak Cities:** Review Hyderabad and Gurugram operations and identify cost-reduction opportunities.
4. **Increase Average Order Value:** Test bundles, add-on products and minimum basket incentives.
5. **Reduce Refunds:** Investigate common refund reasons and improve order accuracy.
6. **Evaluate Free Delivery Carefully:** The experiment showed 14.85% higher delivered orders per assigned user in the free-delivery group. However, additional orders must generate positive incremental contribution before expanding the offer.

## 5. KPIs to Monitor

- Contribution per delivered order
- Night revenue and order volume
- Rider cost per order
- Store utilisation
- Average Order Value
- Refund rate
- On-time delivery rate
- Repeat customer rate
- Incremental contribution from promotions

## 6. Final Recommendation

We recommend **not expanding night operations uniformly under the current cost structure**.

Management should first improve rider efficiency, store utilisation, average order value and city-level profitability. Expansion should be considered only when night operations demonstrate sustainable positive contribution.

The strong repeat customer rate and delivery performance provide a good foundation. With targeted operational improvements, Zippto can work towards making night delivery financially sustainable.

**Prepared for management decision-making – Zippto Night Owl Analytics Project.**