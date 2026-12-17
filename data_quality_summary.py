
"""
Bluestock MF Capstone
Generate data quality summary for 10 datasets.
"""

import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/processed")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

files = [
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

report = []

for filename in files:

    path = DATA_DIR / filename

    if not path.exists():
        report.append({
            "Dataset": filename,
            "Status": "Missing",
            "Rows": 0,
            "Columns": 0,
            "Missing Values": 0,
            "Duplicate Rows": 0
        })
        continue

    df = pd.read_csv(path)

    report.append({
        "Dataset": filename,
        "Status": "Loaded",
        "Rows": len(df),
        "Columns": len(df.columns),
        "Missing Values": int(df.isnull().sum().sum()),
        "Duplicate Rows": int(df.duplicated().sum())
    })

summary = pd.DataFrame(report)

print("\n===== DATA QUALITY SUMMARY =====")
print(summary.to_string(index=False))

summary.to_csv(
    OUTPUT_DIR / "data_quality_summary.csv",
    index=False
)

print("\nSummary saved successfully!")
