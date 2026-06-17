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

## Data Quality Treatment Recommendations

1. **Missing values in `loyalty_tier` (57.75%)**:
   - *Treatment*: Impute missing values with a new category label `'Not Enrolled'`. Since enrollment is optional, nulls represent non-participation, which carries business meaning. Do not drop these rows.

2. **Missing values in `skin_type` (16.71%)**:
   - *Treatment*: Impute missing values with a new category label `'Not Provided'`. This preserves the missingness signal which could itself be correlated with lower engagement/churn.

3. **Missing ratings in `orders.csv` (0.8%)**:
   - *Treatment*: Fill missing ratings with the customer's average rating or the global average rating (3.82) when calculating features, or ignore them when computing average customer ratings (Pandas `.mean()` handles this automatically).

4. **Duplicate-like orders (`_DUP` suffixes)**:
   - *Treatment*: Deduplicate by removing the `_DUP` suffix and dropping duplicate entries based on `order_id` to avoid double-counting order counts and monetary spend.

5. **Outlier order values (`gross_amount` up to ₹24,789)**:
   - *Treatment*: These represent extremely high spend values. Apply a log-transform or cap the spend at the 99th percentile (₹7,500) during feature scaling to prevent them from distorting gradient updates or model coefficients.

6. **Post-snapshot orders**:
   - *Treatment*: Exclude all rows with `order_date > 2025-09-30` from model feature building to prevent target leakage.
