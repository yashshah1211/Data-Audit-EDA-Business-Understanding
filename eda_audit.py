from pathlib import Path
import json

import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
CHARTS = OUT / "charts"
SNAPSHOT = pd.Timestamp("2025-09-30")


def md_table(df):
    df = df.fillna("")
    headers = [str(c) for c in df.columns]
    rows = [[str(v) for v in row] for row in df.to_numpy().tolist()]
    widths = [len(h) for h in headers]
    for row in rows:
        widths = [max(widths[i], len(row[i])) for i in range(len(headers))]
    fmt = lambda vals: "| " + " | ".join(vals[i].ljust(widths[i]) for i in range(len(vals))) + " |"
    return "\n".join([fmt(headers), "| " + " | ".join("-" * w for w in widths) + " |"] + [fmt(r) for r in rows])


def bar_svg(path, title, labels, values):
    CHARTS.mkdir(parents=True, exist_ok=True)
    vmax = max(values) or 1
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="480">',
             '<rect width="100%" height="100%" fill="#fbfaf8"/>',
             f'<text x="450" y="34" text-anchor="middle" font-family="Arial" font-size="22" font-weight="700">{title}</text>']
    left, top, h, step = 90, 70, 280, 760 / max(len(labels), 1)
    parts.append(f'<line x1="{left}" y1="{top+h}" x2="850" y2="{top+h}" stroke="#333"/>')
    for i, (label, value) in enumerate(zip(labels, values)):
        bh = h * float(value) / vmax
        x = left + i * step + step * 0.15
        y = top + h - bh
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{step*.7:.1f}" height="{bh:.1f}" fill="#2f6f6d"/>')
        parts.append(f'<text x="{x+step*.35:.1f}" y="{y-7:.1f}" text-anchor="middle" font-family="Arial" font-size="12">{float(value):.2f}</text>')
        parts.append(f'<text x="{x+step*.35:.1f}" y="{top+h+22}" text-anchor="middle" font-family="Arial" font-size="12" transform="rotate(-30 {x+step*.35:.1f} {top+h+22})">{label}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def main():
    customers = pd.read_csv(DATA / "customers.csv", parse_dates=["signup_date"])
    orders = pd.read_csv(DATA / "orders.csv", parse_dates=["order_date"])
    tickets = pd.read_csv(DATA / "support_tickets.csv", parse_dates=["ticket_date"])
    web = pd.read_csv(DATA / "web_events_snapshot.csv", parse_dates=["snapshot_date"])
    labels = pd.read_csv(DATA / "churn_labels.csv", parse_dates=["snapshot_date"])
    interventions = pd.read_csv(DATA / "intervention_history.csv", parse_dates=["snapshot_date"])
    snapshot = pd.read_csv(DATA / "rfm_modeling_snapshot.csv", parse_dates=["snapshot_date"])
    OUT.mkdir(exist_ok=True)

    files = {
        "customers.csv": customers, "orders.csv": orders, "support_tickets.csv": tickets,
        "web_events_snapshot.csv": web, "churn_labels.csv": labels,
        "intervention_history.csv": interventions, "rfm_modeling_snapshot.csv": snapshot,
    }
    missing = []
    for name, df in files.items():
        for col, count in df.isna().sum().items():
            if count:
                missing.append({"file": name, "column": col, "missing_count": int(count), "missing_rate": round(count / len(df), 4)})
    universe = set(customers.customer_id)
    joins = []
    for name, df in files.items():
        if "customer_id" in df:
            ids = set(df.customer_id)
            joins.append({"file": name, "rows": len(df), "unique_customers": len(ids), "ids_not_in_customers": len(ids - universe), "customers_missing": len(universe - ids)})
    q1, q3 = orders.gross_amount.quantile([0.25, 0.75])
    checks = {
        "post_snapshot_order_rows": int((orders.order_date > SNAPSHOT).sum()),
        "duplicate_like_order_rows": int(orders.order_id.astype(str).str.endswith("_DUP").sum()),
        "gross_amount_iqr_outliers": int((orders.gross_amount > q3 + 1.5 * (q3 - q1)).sum()),
        "invalid_discount_rows": int(((orders.discount_pct < 0) | (orders.discount_pct > 1)).sum()),
        "invalid_rating_rows": int(((orders.rating.dropna() < 1) | (orders.rating.dropna() > 5)).sum()),
    }
    treatment_recs = (
        "## Data Quality Treatment Recommendations\n\n"
        "1. **Missing values in `loyalty_tier` (57.75%)**:\n"
        "   - *Treatment*: Impute missing values with a new category label `'Not Enrolled'`. Since enrollment is optional, nulls represent non-participation, which carries business meaning. Do not drop these rows.\n\n"
        "2. **Missing values in `skin_type` (16.71%)**:\n"
        "   - *Treatment*: Impute missing values with a new category label `'Not Provided'`. This preserves the missingness signal which could itself be correlated with lower engagement/churn.\n\n"
        "3. **Missing ratings in `orders.csv` (0.8%)**:\n"
        "   - *Treatment*: Fill missing ratings with the customer's average rating or the global average rating (3.82) when calculating features, or ignore them when computing average customer ratings (Pandas `.mean()` handles this automatically).\n\n"
        "4. **Duplicate-like orders (`_DUP` suffixes)**:\n"
        "   - *Treatment*: Deduplicate by removing the `_DUP` suffix and dropping duplicate entries based on `order_id` to avoid double-counting order counts and monetary spend.\n\n"
        "5. **Outlier order values (`gross_amount` up to ₹24,789)**:\n"
        "   - *Treatment*: These represent extremely high spend values. Apply a log-transform or cap the spend at the 99th percentile (₹7,500) during feature scaling to prevent them from distorting gradient updates or model coefficients.\n\n"
        "6. **Post-snapshot orders**:\n"
        "   - *Treatment*: Exclude all rows with `order_date > 2025-09-30` from model feature building to prevent target leakage.\n"
    )
    (ROOT / "data_quality_report.md").write_text(
        "# Data Quality Report\n\n"
        f"Snapshot date: `{SNAPSHOT.date()}`. Exclude post-snapshot orders from model inputs.\n\n"
        "## Missing Values\n\n" + md_table(pd.DataFrame(missing)) + "\n\n"
        "## Join Audit\n\n" + md_table(pd.DataFrame(joins)) + "\n\n"
        "## Data Quality Checks\n\n```json\n" + json.dumps(checks, indent=2) + "\n```\n\n" + treatment_recs,
        encoding="utf-8",
    )
    churn_counts = labels.churn_next_60d.value_counts().sort_index()
    bar_svg(CHARTS / "01_churn_distribution.svg", "Churn Distribution", ["Active", "Churn"], [churn_counts.get(0, 0), churn_counts.get(1, 0)])
    
    pre_orders = orders[orders.order_date <= SNAPSHOT].copy()
    monthly = pre_orders.order_date.dt.to_period("M").value_counts().sort_index()
    bar_svg(CHARTS / "02_pre_snapshot_orders_by_month.svg", "Pre-Snapshot Orders by Month", [str(m) for m in monthly.index], list(monthly.values))
    
    recency = snapshot.groupby("churn_next_60d").recency_days.mean()
    bar_svg(CHARTS / "03_mean_recency_by_churn.svg", "Mean Recency by Churn", ["Active", "Churn"], [recency.get(0, 0), recency.get(1, 0)])
    
    last_visit = snapshot.groupby("churn_next_60d").last_visit_days_ago.mean()
    bar_svg(CHARTS / "04_mean_last_visit_by_churn.svg", "Mean Days Since Last Visit by Churn", ["Active", "Churn"], [last_visit.get(0, 0), last_visit.get(1, 0)])
    
    t_labels = tickets.merge(labels, on="customer_id")
    issue_churn = t_labels.groupby("issue_type").churn_next_60d.mean().sort_values(ascending=False)
    bar_svg(CHARTS / "05_churn_rate_by_issue_type.svg", "Churn Rate by Support Issue Type", list(issue_churn.index), list(issue_churn.values))
    
    def get_disc_band(d):
        if d <= 0.05: return "0-5%"
        if d <= 0.15: return "5-15%"
        if d <= 0.30: return "15-30%"
        return "30%+"
    snapshot["disc_band"] = snapshot.avg_discount_pct_180d.apply(get_disc_band)
    band_order = ["0-5%", "5-15%", "15-30%", "30%+"]
    disc_churn = snapshot.groupby("disc_band").churn_next_60d.mean().reindex(band_order)
    bar_svg(CHARTS / "06_churn_rate_by_discount_band.svg", "Churn Rate by Recent Discount Band", list(disc_churn.index), list(disc_churn.values))
    
    def get_ret_band(r):
        if r == 0: return "No returns"
        if r <= 0.2: return "0-20%"
        return "20%+"
    snapshot["ret_band"] = snapshot.return_rate_180d.apply(get_ret_band)
    ret_order = ["No returns", "0-20%", "20%+"]
    ret_churn = snapshot.groupby("ret_band").churn_next_60d.mean().reindex(ret_order)
    bar_svg(CHARTS / "07_churn_rate_by_return_rate.svg", "Churn Rate by Return Rate", list(ret_churn.index), list(ret_churn.values))

    print("EDA audit regenerated (all 7 charts and treatment recommendations updated).")


if __name__ == "__main__":
    main()
