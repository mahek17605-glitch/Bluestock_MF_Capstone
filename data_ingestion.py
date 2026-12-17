
"""
Bluestock MF Capstone
Load and inspect all 10 official CSV datasets.
"""

import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data" / "raw"

DATASETS = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv"
]


def load_datasets():
    """Load and inspect all available CSV datasets."""

    loaded_data = {}

    for filename in DATASETS:

        file_path = DATA_DIR / filename

        if not file_path.exists():
            print(f"Missing dataset: {filename}")
            continue

        df = pd.read_csv(file_path)

        loaded_data[filename] = df

        print("\nDataset:", filename)
        print("Shape:", df.shape)
        print("Columns:", df.columns.tolist())
        print(df.head())

    return loaded_data


if __name__ == "__main__":

    datasets = load_datasets()

    print("\nTotal datasets loaded:", len(datasets))
