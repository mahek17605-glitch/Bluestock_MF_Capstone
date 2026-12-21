
"""
Create and populate the Bluestock Mutual Fund SQLite database.
"""

import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_FILE = PROCESSED_DIR / "bluestock_mf.db"


def load_csv(connection, filename, table_name, source_dir=RAW_DIR):
    """Load a CSV file into a SQLite table."""
    file_path = source_dir / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Missing file: {file_path}")

    df = pd.read_csv(file_path)

    df.to_sql(
        table_name,
        connection,
        if_exists="replace",
        index=False
    )

    print(f"{table_name}: {len(df)} rows loaded")


def main():
    """Create database tables and load available datasets."""

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_FILE) as connection:

        # Load cleaned datasets where available
        load_csv(
            connection,
            "01_fund_master.csv",
            "dim_fund"
        )

        load_csv(
            connection,
            "02_nav_history_clean.csv",
            "fact_nav",
            PROCESSED_DIR
        )

        load_csv(
            connection,
            "03_aum_by_fund_house.csv",
            "fact_aum"
        )

        load_csv(
            connection,
            "04_monthly_sip_inflows.csv",
            "fact_sip"
        )

        load_csv(
            connection,
            "08_investor_transactions_clean.csv",
            "fact_transactions",
            PROCESSED_DIR
        )

        load_csv(
            connection,
            "07_scheme_performance_clean.csv",
            "fact_performance",
            PROCESSED_DIR
        )

        load_csv(
            connection,
            "09_portfolio_holdings.csv",
            "fact_holdings"
        )

        load_csv(
            connection,
            "10_benchmark_indices.csv",
            "fact_benchmark"
        )

        load_csv(
            connection,
            "05_category_inflows.csv",
            "category_inflows"
        )

        load_csv(
            connection,
            "06_industry_folio_count.csv",
            "industry_folio_count"
        )

        # Verify database tables
        tables = pd.read_sql_query(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' ORDER BY name",
            connection
        )

        print("\nDATABASE TABLES:")
        print(tables.to_string(index=False))

    print("\nDATABASE CREATED SUCCESSFULLY!")
    print("Database location:", DB_FILE)


if __name__ == "__main__":
    main()
