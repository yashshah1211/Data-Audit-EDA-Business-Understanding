# Data Quality Report

Snapshot date: `2025-09-30`. Exclude post-snapshot orders from model inputs.

## Missing Values

| file                      | column       | missing_count | missing_rate |
| ------------------------- | ------------ | ------------- | ------------ |
| customers.csv             | loyalty_tier | 1386          | 0.5775       |
| customers.csv             | skin_type    | 401           | 0.1671       |
| orders.csv                | rating       | 80            | 0.008        |
| rfm_modeling_snapshot.csv | loyalty_tier | 1386          | 0.5775       |

## Join Audit

| file                      | rows  | unique_customers | ids_not_in_customers | customers_missing |
| ------------------------- | ----- | ---------------- | -------------------- | ----------------- |
| customers.csv             | 2400  | 2400             | 0                    | 0                 |
| orders.csv                | 10009 | 2400             | 0                    | 0                 |
| support_tickets.csv       | 1921  | 1247             | 0                    | 1153              |
| web_events_snapshot.csv   | 2400  | 2400             | 0                    | 0                 |
| churn_labels.csv          | 2400  | 2400             | 0                    | 0                 |
| intervention_history.csv  | 2400  | 2400             | 0                    | 0                 |
| rfm_modeling_snapshot.csv | 2400  | 2400             | 0                    | 0                 |

## Data Quality Checks

```json
{
  "post_snapshot_order_rows": 1872,
  "duplicate_like_order_rows": 12,
  "gross_amount_iqr_outliers": 536,
  "invalid_discount_rows": 0,
  "invalid_rating_rows": 0
}
```
