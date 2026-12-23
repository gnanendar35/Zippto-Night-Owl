# ZIP P T O - NIGHT OWL
## Operations Intelligence Dashboard

A data analytics project evaluating late-night food delivery operations using Python, Pandas, SQLite, SQL, Streamlit and Plotly.

## Key Findings

| Metric | Result |
|---|---:|
| Total delivered orders | 316,981 |
| Night delivered orders | 29,343 |
| Night order share | 16.89% |
| Night AOV | ₹475.08 |
| Day AOV | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night repeat rate | 85.72% |
| Night refund rate | 2.61% |
| Day refund rate | 1.77% |
| Night contribution per order | -₹22.78 |
| Day contribution per order | ₹97.17 |
| Experiment lift | 14.85% |

## Business Insights

- Night operations have strong repeat customer behaviour.
- Night delivery on-time performance is better than day performance.
- Night contribution is negative at ₹22.78 per order.
- Hyderabad has the weakest night contribution per order at -₹53.96.
- The free-delivery experiment recorded a 14.85% lift.

## Data Cleaning

- Raw order rows: 340,249.
- Unique order IDs: 336,547.
- Duplicate rows removed: 3,702.
- Unique test orders excluded: 900.
- Final cleaned rows: 335,647.
- Timestamps normalised to IST.
- Refund records separated and linked to original orders.

## Dashboard Sections

1. Executive Overview
2. Night vs Day
3. City Economics
4. Customers & Refunds
5. Experiment Analysis

## Technology Stack

Python, Pandas, Matplotlib, Seaborn, SQLite, SQL, Streamlit and Plotly.

## Run the Dashboard

Install dependencies using: pip install -r requirements.txt`n
Ensure outputs/zippto_night_owl.db exists, then run: streamlit run dashboard/app.py`n
## Detailed Report

See
eports/project_report.md for answers to all twelve business questions and the detailed analysis.

## Conclusion

Night demand and customer retention are promising, but current night unit economics are negative. Improving order density and controlling operating costs are essential before expanding night operations.
