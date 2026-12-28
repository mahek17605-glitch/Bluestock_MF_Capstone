
"""
Main ETL Pipeline
Bluestock MF Analytics Platform

Runs data ingestion, cleaning, database creation,
and final validation.
"""

from pathlib import Path
from datetime import datetime
import subprocess
import sys
import sqlite3
import shutil


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

DB_FILE = PROCESSED_DIR / "bluestock_mf.db"

BACKUP_DIR = PROJECT_ROOT / "reports" / "backups"


# --------------------------------------------------
# REQUIRED RAW DATASETS
# --------------------------------------------------

REQUIRED_RAW_FILES = [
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


# --------------------------------------------------
# REQUIRED CLEANED FILES
# --------------------------------------------------

REQUIRED_CLEANED_FILES = [
    "02_nav_history_clean.csv",
    "08_investor_transactions_clean.csv",
    "07_scheme_performance_clean.csv"
]


# --------------------------------------------------
# DATABASE TABLES
# --------------------------------------------------

REQUIRED_TABLES = [
    "dim_fund",
    "fact_nav",
    "fact_aum",
    "fact_sip",
    "fact_transactions",
    "fact_performance",
    "fact_holdings",
    "fact_benchmark",
    "category_inflows",
    "industry_folio_count"
]


# --------------------------------------------------
# RUN PYTHON SCRIPTS
# --------------------------------------------------

def run_script(script_name):

    script_path = PROJECT_ROOT / script_name

    if not script_path.exists():
        raise FileNotFoundError(
            f"Script not found: {script_path}"
        )

    print(f"\nRunning: {script_name}")

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        check=True
    )

    print(f"Completed: {script_name}")


# --------------------------------------------------
# CHECK RAW DATASETS
# --------------------------------------------------

def check_raw_files():

    print("\n===== CHECKING RAW DATASETS =====")

    missing_files = []

    for filename in REQUIRED_RAW_FILES:

        file_path = RAW_DIR / filename

        if file_path.exists():
            print(f"FOUND: {filename}")
        else:
            print(f"MISSING: {filename}")
            missing_files.append(filename)

    if missing_files:
        raise FileNotFoundError(
            f"Missing raw datasets: {missing_files}"
        )

    print("All required raw datasets are available.")


# --------------------------------------------------
# CHECK CLEANED FILES
# --------------------------------------------------

def check_cleaned_files():

    print("\n===== CHECKING CLEANED DATASETS =====")

    for filename in REQUIRED_CLEANED_FILES:

        file_path = PROCESSED_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Cleaned file not found: {file_path}"
            )

        print(f"FOUND: {filename}")


# --------------------------------------------------
# BACKUP EXISTING DATABASE
# --------------------------------------------------

def backup_database():

    if DB_FILE.exists():

        BACKUP_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        backup_file = (
            BACKUP_DIR /
            f"bluestock_mf_backup_{timestamp}.db"
        )

        shutil.copy2(DB_FILE, backup_file)

        print("\nExisting database backed up:")
        print(backup_file)

    else:
        print("\nNo existing database found. Creating a new one.")


# --------------------------------------------------
# VERIFY DATABASE
# --------------------------------------------------

def verify_database():

    print("\n===== DATABASE VALIDATION =====")

    if not DB_FILE.exists():
        raise FileNotFoundError(
            "Database file was not created."
        )

    with sqlite3.connect(DB_FILE) as connection:

        cursor = connection.cursor()

        cursor.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table'"
        )

        existing_tables = {
            row[0] for row in cursor.fetchall()
        }

        for table in REQUIRED_TABLES:

            if table not in existing_tables:
                raise RuntimeError(
                    f"Database table missing: {table}"
                )

            cursor.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            )

            row_count = cursor.fetchone()[0]

            print(f"{table}: {row_count} rows")

    print("\nDatabase verification successful.")
    print("Database location:", DB_FILE)


# --------------------------------------------------
# MAIN ETL PIPELINE
# --------------------------------------------------

def main():

    print("=" * 55)
    print("BLUESTOCK MF ANALYTICS PLATFORM")
    print("MAIN ETL PIPELINE STARTED")
    print("=" * 55)

    try:

        # Step 1: Check raw datasets
        check_raw_files()

        # Step 2: Load and inspect raw datasets
        run_script("data_ingestion.py")

        # Step 3: Clean NAV data
        run_script("nav_cleaning.py")

        # Step 4: Clean investor transactions
        run_script("transaction_cleaning.py")

        # Step 5: Clean scheme performance
        run_script("scheme_performance_cleaning.py")

        # Step 6: Check cleaned files
        check_cleaned_files()

        # Step 7: Backup existing database
        backup_database()

        # Step 8: Create and populate SQLite database
        run_script("create_database.py")

        # Step 9: Verify database tables
        verify_database()

        print("\n" + "=" * 55)
        print("ETL PIPELINE COMPLETED SUCCESSFULLY!")
        print("=" * 55)

    except Exception as error:

        print("\nETL PIPELINE FAILED!")
        print("Error:", error)

        raise SystemExit(1)


if __name__ == "__main__":
    main()
