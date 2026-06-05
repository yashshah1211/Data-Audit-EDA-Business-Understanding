# EDA Summary Tables

## Churn-Split Feature Summary

| metric                | active_mean | churn_mean | churn_minus_active |
| --------------------- | ----------- | ---------- | ------------------ |
| recency_days          | 45.075      | 135.157    | 90.082             |
| frequency_180d        | 2.034       | 1.098      | -0.935             |
| monetary_180d         | 1554.731    | 756.220    | -798.511           |
| return_rate_180d      | 0.048       | 0.076      | 0.028              |
| avg_discount_pct_180d | 0.270       | 0.217      | -0.053             |
| ticket_count_90d      | 0.297       | 0.153      | -0.144             |
| sessions_30d          | 6.732       | 4.023      | -2.709             |
| last_visit_days_ago   | 9.771       | 26.555     | 16.783             |

## Churn-Risk Hypotheses

| hypothesis                                                      | evidence                                                                                                                         | artifact                                           |
| --------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| Customers with stale purchase recency are more likely to churn. | Mean recency is 135.2 days for churners versus 45.1 days for active customers.                                                   | outputs/charts/03_mean_recency_by_churn.svg        |
| Recent app/web inactivity is a strong warning sign.             | Mean last visit age is 26.6 days for churners versus 9.8 days for active customers.                                              | outputs/charts/04_mean_last_visit_by_churn.svg     |
| Some support issue types create higher churn risk.              | The highest observed issue-level churn rate is 44.85% for `product_reaction`.                                                    | outputs/charts/05_churn_rate_by_issue_type.svg     |
| High discount exposure may indicate weak organic loyalty.       | Churn rate varies by recent discount band, so blanket discounting risks subsidizing customers who need a different intervention. | outputs/charts/06_churn_rate_by_discount_band.svg  |
| Returns and product friction deserve retention triage.          | Customers with higher return rates show a different churn profile and may need service/product fixes before offers.              | outputs/charts/07_churn_rate_by_return_rate.svg    |
| Overall purchasing momentum matters.                            | The monthly order trend provides the baseline seasonality/context before campaigns are launched.                                 | outputs/charts/02_pre_snapshot_orders_by_month.svg |
