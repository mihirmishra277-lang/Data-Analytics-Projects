"""
Generate a realistic synthetic E-Commerce transaction dataset and load it into SQLite.
"""
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd


def generate_ecommerce_data(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    n_customers = 1200
    customer_ids = [f"CUST-{i:04d}" for i in range(1, n_customers + 1)]
    countries = ["United States", "United Kingdom", "Canada", "Germany", "Australia"]
    country_probs = [0.45, 0.20, 0.15, 0.10, 0.10]

    # Assign customer archetypes: 20% VIP/Loyal, 50% Regular, 30% One-time/Churned
    archetypes = rng.choice(["vip", "regular", "occasional"], size=n_customers, p=[0.20, 0.50, 0.30])
    customer_country = rng.choice(countries, size=n_customers, p=country_probs)

    categories = {
        "Electronics": (45.0, 350.0),
        "Home & Kitchen": (20.0, 140.0),
        "Apparel": (18.0, 95.0),
        "Beauty & Care": (12.0, 65.0),
        "Sports & Outdoors": (25.0, 180.0),
    }
    cat_names = list(categories.keys())

    start_date = pd.Timestamp("2025-01-01")
    end_date = pd.Timestamp("2025-12-31")
    total_days = (end_date - start_date).days

    rows = []
    order_counter = 10001

    for idx, cust_id in enumerate(customer_ids):
        arch = archetypes[idx]
        country = customer_country[idx]

        # First purchase date
        if arch == "vip":
            first_day = int(rng.integers(0, 120))
            n_orders = int(rng.integers(6, 18))
        elif arch == "regular":
            first_day = int(rng.integers(0, 240))
            n_orders = int(rng.integers(2, 7))
        else:
            first_day = int(rng.integers(0, 330))
            n_orders = int(rng.choice([1, 1, 2], p=[0.7, 0.2, 0.1]))

        for o_idx in range(n_orders):
            if o_idx == 0:
                order_day = first_day
            else:
                gap = int(rng.integers(10, 65)) if arch == "vip" else int(rng.integers(20, 110))
                order_day = min(first_day + o_idx * gap, total_days)

            order_date = start_date + pd.Timedelta(days=order_day)
            cat = rng.choice(cat_names)
            low, high = categories[cat]
            unit_price = round(float(rng.uniform(low, high)), 2)
            quantity = int(rng.choice([1, 1, 1, 2, 3], p=[0.55, 0.20, 0.10, 0.10, 0.05]))
            if arch == "vip":
                quantity = int(rng.choice([1, 2, 3, 4], p=[0.35, 0.35, 0.20, 0.10]))

            rows.append(
                {
                    "order_id": f"ORD-{order_counter}",
                    "customer_id": cust_id,
                    "order_date": order_date.strftime("%Y-%m-%d"),
                    "country": country,
                    "category": cat,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "total_amount": round(quantity * unit_price, 2),
                }
            )
            order_counter += 1

    df = pd.DataFrame(rows).sort_values("order_date").reset_index(drop=True)
    return df


def main() -> None:
    out_dir = Path(__file__).parent
    data_dir = out_dir / "data"
    data_dir.mkdir(exist_ok=True)

    df = generate_ecommerce_data()
    csv_path = data_dir / "ecommerce_transactions.csv"
    df.to_csv(csv_path, index=False)

    db_path = data_dir / "ecommerce.db"
    with sqlite3.connect(db_path) as conn:
        df.to_sql("transactions", conn, if_exists="replace", index=False)

    print(f"Generated {len(df):,} transactions for {df['customer_id'].nunique():,} customers.")
    print(f"Saved CSV: {csv_path}")
    print(f"Saved SQLite DB: {db_path}")


if __name__ == "__main__":
    main()

