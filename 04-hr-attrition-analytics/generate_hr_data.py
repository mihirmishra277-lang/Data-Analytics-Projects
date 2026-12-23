"""
Generate synthetic HR Employee Attrition dataset.
"""
from pathlib import Path
import numpy as np
import pandas as pd


def generate_hr_data(seed: int = 303) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = 2500

    depts = rng.choice(["Engineering", "Sales", "Customer Support", "Operations", "Marketing"], size=n, p=[0.30, 0.25, 0.20, 0.15, 0.10])
    levels = rng.choice(["Junior", "Mid", "Senior", "Lead"], size=n, p=[0.32, 0.38, 0.22, 0.08])
    overtime = rng.choice(["Yes", "No"], size=n, p=[0.28, 0.72])
    tenure = np.round(rng.exponential(scale=4.0, size=n).clip(0.2, 20.0), 1)
    satisfaction = rng.integers(1, 5, size=n)  # 1 (Low) to 4 (High)
    wlb = rng.integers(1, 5, size=n)

    base_income = {"Junior": 3800, "Mid": 6200, "Senior": 9500, "Lead": 12800}
    incomes = [round(base_income[lvl] * float(rng.uniform(0.85, 1.25)), 0) for lvl in levels]

    # Attrition probability driven by overtime, low satisfaction, short tenure, and support/sales
    attrition = []
    for d, lvl, ot, ten, sat in zip(depts, levels, overtime, tenure, satisfaction):
        p = 0.08
        if ot == "Yes":
            p += 0.16
        if sat <= 2:
            p += 0.10
        if ten < 2.0:
            p += 0.07
        if d in ("Sales", "Customer Support"):
            p += 0.05
        if lvl == "Lead":
            p -= 0.05
        attrition.append("Yes" if rng.random() < min(max(p, 0.02), 0.75) else "No")

    return pd.DataFrame(
        {
            "employee_id": [f"EMP-{i:04d}" for i in range(1, n + 1)],
            "department": depts,
            "role_level": levels,
            "tenure_years": tenure,
            "monthly_income": incomes,
            "overtime": overtime,
            "job_satisfaction": satisfaction,
            "work_life_balance": wlb,
            "attrition": attrition,
        }
    )


def main() -> None:
    base_dir = Path(__file__).parent
    data_dir = base_dir / "data"
    data_dir.mkdir(exist_ok=True)
    df = generate_hr_data()
    csv_path = data_dir / "hr_employees.csv"
    df.to_csv(csv_path, index=False)
    print(f"Generated {len(df):,} employee records -> {csv_path}")


if __name__ == "__main__":
    main()

