"""
Generate synthetic SaaS A/B testing & product funnel dataset.
"""
from pathlib import Path
import numpy as np
import pandas as pd


def generate_ab_data(seed: int = 101) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n_users = 20000

    user_ids = [f"USR-{i:05d}" for i in range(1, n_users + 1)]
    groups = rng.choice(["control", "treatment"], size=n_users, p=[0.5, 0.5])
    devices = rng.choice(["Mobile", "Desktop"], size=n_users, p=[0.62, 0.38])
    countries = rng.choice(["US", "UK", "CA", "DE", "IN"], size=n_users, p=[0.42, 0.18, 0.15, 0.13, 0.12])

    # Funnel probabilities
    rows = []
    for uid, grp, dev, ctry in zip(user_ids, groups, devices, countries):
        # Stage 1: Landing (all users)
        landing = 1
        # Stage 2: Signup
        p_signup = 0.42 if dev == "Desktop" else 0.36
        if grp == "treatment":
            p_signup += 0.035
        signup = int(rng.random() < p_signup)

        # Stage 3: Add Payment (conditional on signup)
        p_pay = 0.48 if dev == "Desktop" else 0.40
        if grp == "treatment":
            p_pay += 0.04
        add_payment = int(signup and (rng.random() < p_pay))

        # Stage 4: Purchase (conditional on add_payment)
        p_purch = 0.72 if grp == "control" else 0.76
        purchased = int(add_payment and (rng.random() < p_purch))

        revenue = round(float(rng.uniform(29, 149)), 2) if purchased else 0.0

        rows.append(
            {
                "user_id": uid,
                "group": grp,
                "device": dev,
                "country": ctry,
                "landing": landing,
                "signup": signup,
                "add_payment": add_payment,
                "purchased": purchased,
                "revenue": revenue,
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    base_dir = Path(__file__).parent
    data_dir = base_dir / "data"
    data_dir.mkdir(exist_ok=True)

    df = generate_ab_data()
    csv_path = data_dir / "ab_test_events.csv"
    df.to_csv(csv_path, index=False)
    print(f"Generated {len(df):,} user records -> {csv_path}")


if __name__ == "__main__":
    main()

