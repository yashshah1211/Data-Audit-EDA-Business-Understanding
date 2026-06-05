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
    (ROOT / "data_quality_report.md").write_text(
        "# Data Quality Report\n\n"
        f"Snapshot date: `{SNAPSHOT.date()}`. Exclude post-snapshot orders from model inputs.\n\n"
        "## Missing Values\n\n" + md_table(pd.DataFrame(missing)) + "\n\n"
        "## Join Audit\n\n" + md_table(pd.DataFrame(joins)) + "\n\n"
        "## Data Quality Checks\n\n```json\n" + json.dumps(checks, indent=2) + "\n```\n",
        encoding="utf-8",
    )
    churn_counts = labels.churn_next_60d.value_counts().sort_index()
    bar_svg(CHARTS / "01_churn_distribution.svg", "Churn Distribution", ["Active", "Churn"], [churn_counts.get(0, 0), churn_counts.get(1, 0)])
    recency = snapshot.groupby("churn_next_60d").recency_days.mean()
    bar_svg(CHARTS / "03_mean_recency_by_churn.svg", "Mean Recency by Churn", ["Active", "Churn"], [recency.get(0, 0), recency.get(1, 0)])
    print("EDA audit regenerated.")


if __name__ == "__main__":
    main()
