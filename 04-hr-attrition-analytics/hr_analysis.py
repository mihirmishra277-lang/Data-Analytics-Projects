"""
HR Employee Attrition & Workforce Analytics
using Kaggle's IBM HR Analytics Employee Attrition dataset.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def main() -> None:
    base_dir = Path(__file__).parent
    df = pd.read_csv(base_dir / "WA_Fn-UseC_-HR-Employee-Attrition.csv")
    data_dir = base_dir / "data"
    out_dir = base_dir / "outputs"
    data_dir.mkdir(exist_ok=True)
    out_dir.mkdir(exist_ok=True)

    df.to_csv(data_dir / "hr_employees.csv", index=False)

    df["attrition_flag"] = (df["Attrition"] == "Yes").astype(int)
    overall_rate = df["attrition_flag"].mean() * 100

    sns.set_theme(style="whitegrid")

    # 1. Attrition by Department
    dept_rate = (df.groupby("Department")["attrition_flag"].mean() * 100).sort_values(ascending=False).reset_index()
    plt.figure(figsize=(8.5, 5))
    ax = sns.barplot(data=dept_rate, x="Department", y="attrition_flag", palette="Reds_r")
    plt.title("Employee Attrition Rate by Department (IBM HR)", fontsize=13, fontweight="bold", pad=12)
    plt.ylabel("Attrition Rate (%)")
    plt.xlabel("Department")
    for c in ax.containers:
        ax.bar_label(c, fmt="%.1f%%", padding=3, fontsize=9)
    plt.tight_layout()
    plt.savefig(out_dir / "attrition_by_dept.png", dpi=150)
    plt.close()

    # 2. Attrition by Overtime & Job Satisfaction
    ot_sat = (df.groupby(["OverTime", "JobSatisfaction"])["attrition_flag"].mean() * 100).reset_index()
    plt.figure(figsize=(8.5, 5))
    sns.barplot(data=ot_sat, x="JobSatisfaction", y="attrition_flag", hue="OverTime", palette=["#3b82f6", "#ef4444"])
    plt.title("Attrition Rate by Job Satisfaction & Overtime", fontsize=13, fontweight="bold", pad=12)
    plt.ylabel("Attrition Rate (%)")
    plt.xlabel("Job Satisfaction (1 = Low, 4 = High)")
    plt.tight_layout()
    plt.savefig(out_dir / "attrition_by_overtime.png", dpi=150)
    plt.close()

    print("=== HR Attrition Summary (IBM HR Kaggle Dataset) ===")
    print(f"Total Employees: {len(df):,}")
    print(f"Overall Attrition Rate: {overall_rate:.1f}%")
    print("\nAttrition by Overtime:")
    print((df.groupby("OverTime")["attrition_flag"].mean() * 100).round(1))
    print("\nAttrition by Department:")
    print(dept_rate.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
