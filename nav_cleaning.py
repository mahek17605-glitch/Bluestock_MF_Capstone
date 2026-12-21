
"""
Clean and validate mutual fund NAV history data.
"""

import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data/raw/02_nav_history.csv"
OUTPUT_FILE = BASE_DIR / "data/processed/02_nav_history_clean.csv"


def clean_nav_data():
    """Clean, validate, and save historical NAV records."""

    # Load dataset
    df = pd.read_csv(INPUT_FILE)

    print("Original dataset shape:", df.shape)

    # Standardize column names
    df.columns = df.columns.str.strip().str.lower()

    # Convert data types
    df["amfi_code"] = pd.to_numeric(
        df["amfi_code"], errors="coerce"
    )

    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    df["nav"] = pd.to_numeric(
        df["nav"], errors="coerce"
    )

    # Remove invalid AMFI codes and dates
    df = df.dropna(subset=["amfi_code", "date"])

    # Sort records
    df = df.sort_values(["amfi_code", "date"])

    # Replace invalid NAV values
    df.loc[df["nav"] <= 0, "nav"] = pd.NA

    # Forward-fill missing NAV within each scheme
    df["nav"] = df.groupby("amfi_code")["nav"].ffill()

    # Remove remaining missing or invalid NAV records
    df = df.dropna(subset=["nav"])
    df = df[df["nav"] > 0]

    # Convert AMFI code to integer
    df["amfi_code"] = df["amfi_code"].astype("int64")

    # Remove duplicate scheme-date records
    df = df.drop_duplicates(
        subset=["amfi_code", "date"],
        keep="last"
    )

    # Final sorting
    df = df.sort_values(["amfi_code", "date"])

    # Save cleaned dataset
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_FILE, index=False)

    # Display validation results
    print("\n===== NAV CLEANING COMPLETED =====")
    print("Final dataset shape:", df.shape)
    print("Unique schemes:", df["amfi_code"].nunique())
    print("Duplicate records:", df.duplicated(
        subset=["amfi_code", "date"]
    ).sum())
    print("Missing values:")
    print(df.isnull().sum())
    print("\nSaved file:", OUTPUT_FILE)


if __name__ == "__main__":
    clean_nav_data()
