
"""
Investor Transaction Data Cleaning
Bluestock MF Analytics Platform - Day 2

Cleans transaction dates, amounts, transaction types,
and KYC status. Saves the cleaned dataset.
"""

import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data/raw/08_investor_transactions.csv"
OUTPUT_FILE = BASE_DIR / "data/processed/08_investor_transactions_clean.csv"

# Load dataset
df = pd.read_csv(INPUT_FILE)

print("Original dataset shape:", df.shape)

# Standardize column names
df.columns = df.columns.str.strip().str.lower()

# Clean text columns
text_columns = [
    "investor_id", "transaction_type", "state",
    "city", "city_tier", "age_group", "gender",
    "payment_mode", "kyc_status"
]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()

# Convert transaction date
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"],
    errors="coerce"
)

# Convert numeric columns
df["amount_inr"] = pd.to_numeric(
    df["amount_inr"], errors="coerce"
)

df["amfi_code"] = pd.to_numeric(
    df["amfi_code"], errors="coerce"
)

df["annual_income_lakh"] = pd.to_numeric(
    df["annual_income_lakh"], errors="coerce"
)

# Standardize transaction types
df["transaction_type"] = (
    df["transaction_type"].str.upper()
    .str.strip()
)

type_mapping = {
    "SIP": "SIP",
    "LUMPSUM": "Lumpsum",
    "LUMP SUM": "Lumpsum",
    "REDEMPTION": "Redemption"
}

df["transaction_type"] = (
    df["transaction_type"].replace(type_mapping)
)

# Remove completely duplicated rows
before = len(df)
df = df.drop_duplicates()
duplicates_removed = before - len(df)

# Remove records with invalid essential fields
df = df.dropna(
    subset=[
        "investor_id",
        "transaction_date",
        "amfi_code",
        "transaction_type",
        "amount_inr"
    ]
)

# Validate transaction amounts
df = df[df["amount_inr"] > 0]

# Validate AMFI codes
df = df[df["amfi_code"] > 0]
df["amfi_code"] = df["amfi_code"].astype("int64")

# Validate income
df = df[
    df["annual_income_lakh"].isna()
    | (df["annual_income_lakh"] >= 0)
]

# Check transaction categories
valid_types = ["SIP", "Lumpsum", "Redemption"]

unknown_types = sorted(
    df.loc[
        ~df["transaction_type"].isin(valid_types),
        "transaction_type"
    ].dropna().unique().tolist()
)

# Save cleaned dataset
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(OUTPUT_FILE, index=False)

# Cleaning summary
print("\nTRANSACTION CLEANING COMPLETED")
print("Final shape:", df.shape)
print("Duplicates removed:", duplicates_removed)
print("Invalid transaction types:", unknown_types)
print("Missing values:\n", df.isnull().sum())
print("Saved file:", OUTPUT_FILE)
