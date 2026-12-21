
"""
Clean and validate mutual fund scheme performance data.
"""

import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data/raw/07_scheme_performance.csv"
OUTPUT_FILE = BASE_DIR / "data/processed/07_scheme_performance_clean.csv"

# Load dataset
df = pd.read_csv(INPUT_FILE)

print("Original dataset shape:", df.shape)

# Clean column names
df.columns = df.columns.str.strip().str.lower()

# Convert AMFI code
df["amfi_code"] = pd.to_numeric(
    df["amfi_code"], errors="coerce"
)

# Numeric columns
numeric_columns = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct",
    "aum_crore",
    "expense_ratio_pct",
    "morningstar_rating"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Clean text columns
text_columns = ["scheme_name", "fund_house", "category", "risk_grade"]

for col in text_columns:
    if col in df.columns:
        df[col] = df[col].astype("string").str.strip()

# Remove duplicate schemes
df = df.drop_duplicates(subset=["amfi_code"])

# Remove invalid AMFI codes
df = df.dropna(subset=["amfi_code"])
df = df[df["amfi_code"] > 0]
df["amfi_code"] = df["amfi_code"].astype("int64")

# Validate expense ratio
df.loc[
    (df["expense_ratio_pct"] < 0) |
    (df["expense_ratio_pct"] > 10),
    "expense_ratio_pct"
] = pd.NA

# Validate AUM
df.loc[df["aum_crore"] < 0, "aum_crore"] = pd.NA

# Save cleaned data
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

print("\nSCHEME PERFORMANCE CLEANING COMPLETED")
print("Final shape:", df.shape)
print("Missing values:")
print(df.isnull().sum())
print("Saved:", OUTPUT_FILE)
