"""
Build a self-contained interactive HTML KPI Dashboard for Sales & Supply Chain
using Kaggle's DataCoSupplyChainDataset.csv.
"""
import json
from pathlib import Path
import pandas as pd


def main() -> None:
    base_dir = Path(__file__).parent
    raw_path = base_dir / "DataCoSupplyChainDataset.csv"
    data_dir = base_dir / "data"
    out_dir = base_dir / "outputs"
    data_dir.mkdir(exist_ok=True)
    out_dir.mkdir(exist_ok=True)

    use_cols = [
        "Order Id", "order date (DateOrders)", "Market", "Category Name",
        "Shipping Mode", "Days for shipping (real)", "Late_delivery_risk",
        "Sales", "Order Profit Per Order",
    ]
    df = pd.read_csv(raw_path, usecols=use_cols, encoding="latin1")
    df = df.rename(columns={
        "Order Id": "order_id",
        "order date (DateOrders)": "order_date_raw",
        "Market": "region",
        "Category Name": "category",
        "Shipping Mode": "ship_mode",
        "Days for shipping (real)": "delivery_days",
        "Late_delivery_risk": "late_delivery",
        "Sales": "sales",
        "Order Profit Per Order": "profit",
    })
    df["order_date"] = pd.to_datetime(df["order_date_raw"], format="mixed")
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)

    # Save cleaned CSV for Power BI
    df.drop(columns=["order_date_raw"]).to_csv(data_dir / "supply_chain_orders.csv", index=False)

    total_sales = round(float(df["sales"].sum()), 2)
    total_profit = round(float(df["profit"].sum()), 2)
    profit_margin = round(100 * total_profit / total_sales, 1)
    on_time_pct = round(100 * (1 - df["late_delivery"].mean()), 1)
    avg_delivery = round(float(df["delivery_days"].mean()), 2)

    monthly = df.groupby("order_month").agg(sales=("sales", "sum"), profit=("profit", "sum")).reset_index().sort_values("order_month")
    by_region = df.groupby("region").agg(sales=("sales", "sum"), profit=("profit", "sum")).reset_index()
    by_mode = df.groupby("ship_mode").agg(on_time=("late_delivery", lambda x: round(100 * (1 - x.mean()), 1))).reset_index()

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>DataCo Supply Chain KPI Dashboard</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; padding: 24px; }}
    h1 {{ margin: 0 0 6px 0; font-size: 24px; }}
    .subtitle {{ color: #475569; margin-bottom: 24px; font-size: 14px; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 24px; }}
    .card {{ background: #fff; border-radius: 10px; padding: 16px 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
    .kpi-label {{ font-size: 12px; color: #64748b; text-transform: uppercase; letter-spacing: 0.04em; }}
    .kpi-value {{ font-size: 26px; font-weight: 700; margin-top: 6px; color: #1e293b; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 20px; }}
    canvas {{ max-height: 300px; }}
  </style>
</head>
<body>
  <h1>DataCo Supply Chain Executive Dashboard</h1>
  <div class="subtitle">{len(df):,} Order Items | Kaggle DataCo Smart Supply Chain Dataset</div>
  <div class="kpis">
    <div class="card"><div class="kpi-label">Total Revenue</div><div class="kpi-value">${total_sales:,.0f}</div></div>
    <div class="card"><div class="kpi-label">Total Profit</div><div class="kpi-value">${total_profit:,.0f}</div></div>
    <div class="card"><div class="kpi-label">Profit Margin</div><div class="kpi-value">{profit_margin}%</div></div>
    <div class="card"><div class="kpi-label">On-Time Delivery</div><div class="kpi-value">{on_time_pct}%</div></div>
    <div class="card"><div class="kpi-label">Avg Delivery Days</div><div class="kpi-value">{avg_delivery}d</div></div>
  </div>
  <div class="grid">
    <div class="card"><h3>Monthly Revenue &amp; Profit</h3><canvas id="monthlyChart"></canvas></div>
    <div class="card"><h3>Revenue by Market</h3><canvas id="regionChart"></canvas></div>
    <div class="card"><h3>On-Time Delivery % by Shipping Mode</h3><canvas id="modeChart"></canvas></div>
  </div>
  <script>
    const monthly = {json.dumps(monthly.to_dict(orient="records"))};
    const regions = {json.dumps(by_region.to_dict(orient="records"))};
    const modes = {json.dumps(by_mode.to_dict(orient="records"))};

    new Chart(document.getElementById('monthlyChart'), {{
      type: 'line',
      data: {{
        labels: monthly.map(d => d.order_month),
        datasets: [
          {{ label: 'Revenue ($)', data: monthly.map(d => d.sales), borderColor: '#2563eb', tension: 0.3 }},
          {{ label: 'Profit ($)', data: monthly.map(d => d.profit), borderColor: '#16a34a', tension: 0.3 }}
        ]
      }}
    }});

    new Chart(document.getElementById('regionChart'), {{
      type: 'bar',
      data: {{
        labels: regions.map(d => d.region),
        datasets: [{{ label: 'Revenue ($)', data: regions.map(d => d.sales), backgroundColor: '#3b82f6' }}]
      }}
    }});

    new Chart(document.getElementById('modeChart'), {{
      type: 'bar',
      data: {{
        labels: modes.map(d => d.ship_mode),
        datasets: [{{ label: 'On-Time %', data: modes.map(d => d.on_time), backgroundColor: '#10b981' }}]
      }},
      options: {{ scales: {{ y: {{ min: 0, max: 100 }} }} }}
    }});
  </script>
</body>
</html>"""

    out_file = out_dir / "dashboard.html"
    out_file.write_text(html, encoding="utf-8")
    print(f"Processed {len(df):,} rows -> {out_file}")


if __name__ == "__main__":
    main()
