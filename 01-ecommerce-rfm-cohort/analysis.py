"""
E-Commerce Customer Retention, RFM Segmentation, and Pareto Analysis
using Kaggle's Online Retail II dataset.
"""
import sqlite3
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def assign_rfm_segment(row: pd.Series) -> str:
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal Customers"
    if r >= 4 and f <= 2:
        return "New / Promising"
    if r <= 2 and f >= 3:
        return "At Risk"
    if r <= 2 and f <= 2:
        return "Hibernating"
    return "Needs Attention"


def main() -> None:
    base_dir = Path(__file__).parent
    raw_path = base_dir / "online_retail_II.csv"
    data_dir = base_dir / "data"
    out_dir = base_dir / "outputs"
    data_dir.mkdir(exist_ok=True)
    out_dir.mkdir(exist_ok=True)

    df = pd.read_csv(raw_path, encoding="latin1")
    df = df.dropna(subset=["Customer ID"]).copy()
    df["Invoice"] = df["Invoice"].astype(str)
    df = df[~df["Invoice"].str.startswith("C")]
    df = df[(df["Quantity"] > 0) & (df["Price"] > 0)].copy()

    df["order_id"] = df["Invoice"]
    df["customer_id"] = df["Customer ID"].astype(int).astype(str)
    df["order_date"] = pd.to_datetime(df["InvoiceDate"])
    df["total_amount"] = df["Quantity"] * df["Price"]
    df["country"] = df["Country"]

    # Save cleaned dataset for Power BI & SQLite
    clean_cols = ["order_id", "customer_id", "order_date", "country", "Quantity", "Price", "total_amount"]
    df[clean_cols].to_csv(data_dir / "ecommerce_transactions.csv", index=False)
    with sqlite3.connect(data_dir / "ecommerce.db") as conn:
        df[clean_cols].to_sql("transactions", conn, if_exists="replace", index=False)

    ref_date = df["order_date"].max() + pd.Timedelta(days=1)

    # 1. RFM Calculation
    rfm = (
        df.groupby("customer_id")
        .agg(
            recency_days=("order_date", lambda x: (ref_date - x.max()).days),
            frequency=("order_id", "nunique"),
            monetary=("total_amount", "sum"),
        )
        .reset_index()
    )

    rfm["r_score"] = pd.qcut(rfm["recency_days"].rank(method="first"), q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["segment"] = rfm.apply(assign_rfm_segment, axis=1)

    seg_summary = (
        rfm.groupby("segment")
        .agg(
            customers=("customer_id", "count"),
            avg_recency=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            total_revenue=("monetary", "sum"),
        )
        .sort_values("total_revenue", ascending=False)
    )
    seg_summary["revenue_share_pct"] = 100 * seg_summary["total_revenue"] / seg_summary["total_revenue"].sum()
    seg_summary.to_csv(out_dir / "rfm_segment_summary.csv")

    # Plot 1: RFM Segment Revenue
    sns.set_theme(style="whitegrid")
    fig, ax1 = plt.subplots(figsize=(10, 5.5))
    order = seg_summary.index.tolist()
    sns.barplot(x=order, y=seg_summary["total_revenue"], palette="viridis", ax=ax1)
    ax1.set_title("Revenue Contribution by RFM Customer Segment (Online Retail II)", fontsize=13, fontweight="bold", pad=12)
    ax1.set_xlabel("RFM Segment", fontsize=11)
    ax1.set_ylabel("Total Revenue (£)", fontsize=11)
    ax1.tick_params(axis="x", rotation=20)
    for idx, val in enumerate(seg_summary["total_revenue"]):
        pct = seg_summary["revenue_share_pct"].iloc[idx]
        ax1.text(idx, val + seg_summary["total_revenue"].max() * 0.015, f"£{val:,.0f}\n({pct:.1f}%)", ha="center", fontsize=9)
    plt.tight_layout()
    plt.savefig(out_dir / "rfm_segments.png", dpi=150)
    plt.close()

    # 2. Monthly Cohort Retention Analysis
    df["order_month"] = df["order_date"].dt.to_period("M")
    df["cohort_month"] = df.groupby("customer_id")["order_date"].transform("min").dt.to_period("M")
    df["cohort_index"] = (df["order_month"] - df["cohort_month"]).apply(lambda x: x.n)

    cohort_counts = df.groupby(["cohort_month", "cohort_index"])["customer_id"].nunique().unstack(fill_value=0)
    cohort_sizes = cohort_counts.iloc[:, 0]
    retention = cohort_counts.divide(cohort_sizes, axis=0) * 100

    plt.figure(figsize=(12, 7))
    sns.heatmap(
        retention.iloc[:12, :10],
        annot=True,
        fmt=".0f",
        cmap="YlGnBu",
        cbar_kws={"label": "Retention (%)"},
        vmin=0,
        vmax=100,
    )
    plt.title("Monthly Customer Retention Cohort Matrix (%)", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Months Since First Purchase")
    plt.ylabel("Acquisition Cohort")
    plt.tight_layout()
    plt.savefig(out_dir / "cohort_heatmap.png", dpi=150)
    plt.close()

    # 3. Pareto 80/20 Curve
    rfm_sorted = rfm.sort_values("monetary", ascending=False).reset_index(drop=True)
    rfm_sorted["cum_rev_pct"] = 100 * rfm_sorted["monetary"].cumsum() / rfm_sorted["monetary"].sum()
    rfm_sorted["cum_cust_pct"] = 100 * (np.arange(len(rfm_sorted)) + 1) / len(rfm_sorted)
    top_20_rev = rfm_sorted.loc[rfm_sorted["cum_cust_pct"] <= 20, "cum_rev_pct"].max()

    plt.figure(figsize=(9, 5.5))
    plt.plot(rfm_sorted["cum_cust_pct"], rfm_sorted["cum_rev_pct"], color="#2563eb", linewidth=2.5, label="Cumulative Revenue")
    plt.axvline(20, color="#dc2626", linestyle="--", label=f"Top 20% Customers = {top_20_rev:.1f}% Revenue")
    plt.axhline(top_20_rev, color="#dc2626", linestyle=":")
    plt.title("Pareto Analysis: Customer Revenue Concentration", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Cumulative % of Customers")
    plt.ylabel("Cumulative % of Revenue")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "pareto_revenue.png", dpi=150)
    plt.close()

    print("=== E-Commerce RFM & Retention Summary (Kaggle Online Retail II) ===")
    print(f"Total Revenue: £{df['total_amount'].sum():,.2f}")
    print(f"Total Orders:  {df['order_id'].nunique():,}")
    print(f"Customers:     {df['customer_id'].nunique():,}")
    print(f"Top 20% Customers generate {top_20_rev:.1f}% of total revenue.")
    print(seg_summary[["customers", "avg_recency", "avg_frequency", "revenue_share_pct"]].round(1))


if __name__ == "__main__":
    main()
