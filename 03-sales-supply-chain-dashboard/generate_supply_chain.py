"""
Generate synthetic Sales & Supply Chain dataset and load into SQLite.
"""
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd


def generate_supply_chain_data(seed: int = 202) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n_orders = 10000

    regions = ["North America", "Europe", "Asia Pacific", "Latin America"]
    region_probs = [0.40, 0.28, 0.22, 0.10]
    categories = ["Technology", "Office Supplies", "Furniture"]
    ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]
    ship_probs = [0.55, 0.22, 0.15, 0.08]
    sla_map = {"Standard Class": 5, "Second Class": 3, "First Class": 2, "Same Day": 1}

    start = pd.Timestamp("2025-01-01")
    order_offsets = rng.integers(0, 365, size=n_orders)
    order_dates = [start + pd.Timedelta(days=int(d)) for d in order_offsets]

    chosen_regions = rng.choice(regions, size=n_orders, p=region_probs)
    chosen_cats = rng.choice(categories, size=n_orders, p=[0.35, 0.40, 0.25])
    chosen_modes = rng.choice(ship_modes, size=n_orders, p=ship_probs)

    rows = []
    for i in range(n_orders):
        mode = chosen_modes[i]
        sla = sla_map[mode]
        # Realistic delivery delay distribution
        delay_noise = int(rng.choice([-1, 0, 0, 1, 2, 3], p=[0.10, 0.40, 0.20, 0.15, 0.10, 0.05]))
        delivery_days = max(0, sla + delay_noise)
        late = int(delivery_days > sla)

        cat = chosen_cats[i]
        if cat == "Technology":
            sales = round(float(rng.uniform(120, 1800)), 2)
            margin = float(rng.uniform(0.12, 0.28))
        elif cat == "Furniture":
            sales = round(float(rng.uniform(80, 1200)), 2)
            margin = float(rng.uniform(0.04, 0.16))
        else:
            sales = round(float(rng.uniform(15, 250)), 2)
            margin = float(rng.uniform(0.18, 0.35))

        profit = round(sales * margin - (15.0 if late else 0.0), 2)

        rows.append(
            {
                "order_id": f"SC-{100001 + i}",
                "order_date": order_dates[i].strftime("%Y-%m-%d"),
                "region": chosen_regions[i],
                "category": cat,
                "ship_mode": mode,
                "sla_target_days": sla,
                "delivery_days": delivery_days,
                "late_delivery": late,
                "sales": sales,
                "profit": profit,
            }
        )

    return pd.DataFrame(rows).sort_values("order_date").reset_index(drop=True)


def main() -> None:
    base_dir = Path(__file__).parent
    data_dir = base_dir / "data"
    data_dir.mkdir(exist_ok=True)

    df = generate_supply_chain_data()
    df.to_csv(data_dir / "supply_chain_orders.csv", index=False)

    with sqlite3.connect(data_dir / "supply_chain.db") as conn:
        df.to_sql("orders", conn, if_exists="replace", index=False)

    print(f"Generated {len(df):,} supply chain orders -> {data_dir}")


if __name__ == "__main__":
    main()

