"""
A/B Testing & Conversion Analysis using Kaggle's ab_data.csv.
Includes Data Cleaning (removing group/page mismatches & duplicate users),
Sample Ratio Mismatch (SRM) check, Two-Proportion Z-test, and 95% CI.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats


def two_proportion_ztest(conv_a: int, n_a: int, conv_b: int, n_b: int):
    p_a = conv_a / n_a
    p_b = conv_b / n_b
    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    z_stat = (p_b - p_a) / se_pool
    p_val = 2 * (1 - stats.norm.cdf(abs(z_stat)))

    se_diff = np.sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    ci_low = (p_b - p_a) - 1.96 * se_diff
    ci_high = (p_b - p_a) + 1.96 * se_diff
    return p_a, p_b, z_stat, p_val, ci_low, ci_high


def main() -> None:
    base_dir = Path(__file__).parent
    df_raw = pd.read_csv(base_dir / "ab_data.csv")
    data_dir = base_dir / "data"
    out_dir = base_dir / "outputs"
    data_dir.mkdir(exist_ok=True)
    out_dir.mkdir(exist_ok=True)

    # Clean mismatched group/landing_page rows and duplicate user_ids
    mask = ((df_raw["group"] == "control") & (df_raw["landing_page"] == "old_page")) | (
        (df_raw["group"] == "treatment") & (df_raw["landing_page"] == "new_page")
    )
    df = df_raw[mask].drop_duplicates(subset=["user_id"]).copy()
    df["date"] = pd.to_datetime(df["timestamp"]).dt.date
    df.to_csv(data_dir / "ab_test_events.csv", index=False)

    # 1. Sample Ratio Mismatch (SRM) Check
    counts = df["group"].value_counts()
    _, p_srm = stats.chisquare([counts["control"], counts["treatment"]])

    # 2. Overall Conversion Z-Test
    ctrl = df[df["group"] == "control"]
    trt = df[df["group"] == "treatment"]
    p_a, p_b, z_stat, p_val, ci_low, ci_high = two_proportion_ztest(
        int(ctrl["converted"].sum()), len(ctrl),
        int(trt["converted"].sum()), len(trt),
    )

    sns.set_theme(style="whitegrid")

    # Plot 1: Conversion Rate by Group
    grp_df = df.groupby("group")["converted"].mean().reset_index()
    grp_df["conversion_pct"] = grp_df["converted"] * 100
    plt.figure(figsize=(7, 5))
    ax = sns.barplot(data=grp_df, x="group", y="conversion_pct", palette=["#64748b", "#2563eb"])
    plt.title("Conversion Rate: Control (Old Page) vs. Treatment (New Page)", fontsize=12, fontweight="bold", pad=12)
    plt.ylabel("Conversion Rate (%)")
    plt.xlabel("Experiment Group")
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f%%", padding=3, fontsize=10)
    plt.tight_layout()
    plt.savefig(out_dir / "ab_conversion_lift.png", dpi=150)
    plt.close()

    # Plot 2: Daily Conversion Trend
    daily = df.groupby(["date", "group"])["converted"].mean().unstack() * 100
    plt.figure(figsize=(10, 5))
    plt.plot(daily.index, daily["control"], label="Control (old_page)", color="#64748b", linewidth=2)
    plt.plot(daily.index, daily["treatment"], label="Treatment (new_page)", color="#2563eb", linewidth=2)
    plt.title("Daily Conversion Rate Trend", fontsize=13, fontweight="bold", pad=12)
    plt.ylabel("Conversion Rate (%)")
    plt.xticks(rotation=30)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "ab_daily_trend.png", dpi=150)
    plt.close()

    print("=== A/B Test Summary (Kaggle ab_data.csv) ===")
    print(f"Raw rows: {len(df_raw):,} -> Cleaned unique users: {len(df):,}")
    print(f"SRM Check p-value: {p_srm:.4f} ({'PASS' if p_srm > 0.01 else 'FAIL'})")
    print(f"Control Conversion:   {p_a*100:.2f}% (n={len(ctrl):,})")
    print(f"Treatment Conversion: {p_b*100:.2f}% (n={len(trt):,})")
    print(f"Absolute Lift:        {(p_b - p_a)*100:+.2f} pp (95% CI: [{ci_low*100:+.2f}, {ci_high*100:+.2f}] pp)")
    print(f"Z-statistic: {z_stat:.3f}, p-value: {p_val:.4f} ({'Statistically Significant' if p_val < 0.05 else 'Not Significant'})")


if __name__ == "__main__":
    main()
