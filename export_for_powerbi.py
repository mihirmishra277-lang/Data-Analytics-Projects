"""
Export clean, Power BI-ready CSV datasets for all 4 projects into ./powerbi-data/.
"""
from pathlib import Path
import shutil


def main() -> None:
    root = Path(__file__).parent
    pbi_dir = root / "powerbi-data"
    pbi_dir.mkdir(exist_ok=True)

    exports = {
        root / "01-ecommerce-rfm-cohort" / "data" / "ecommerce_transactions.csv": pbi_dir / "01_ecommerce_transactions.csv",
        root / "01-ecommerce-rfm-cohort" / "outputs" / "rfm_segment_summary.csv": pbi_dir / "01_rfm_segment_summary.csv",
        root / "02-saas-ab-testing-funnel" / "data" / "ab_test_events.csv": pbi_dir / "02_saas_ab_test_events.csv",
        root / "03-sales-supply-chain-dashboard" / "data" / "supply_chain_orders.csv": pbi_dir / "03_supply_chain_orders.csv",
        root / "04-hr-attrition-analytics" / "data" / "hr_employees.csv": pbi_dir / "04_hr_employees.csv",
    }

    for src, dst in exports.items():
        if src.exists():
            shutil.copy2(src, dst)
            print(f"Exported -> {dst.name}")
        else:
            print(f"Missing source: {src}")


if __name__ == "__main__":
    main()

