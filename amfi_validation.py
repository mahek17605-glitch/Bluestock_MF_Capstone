
"""
Bluestock MF Capstone
AMFI Scheme Code Validation
"""

import pandas as pd
from pathlib import Path

# Load datasets
fund_master = pd.read_csv(
    "data/raw/01_fund_master.csv"
)

nav_history = pd.read_csv(
    "data/raw/02_nav_history.csv"
)

# Convert codes to consistent numeric format
fund_master["amfi_code"] = pd.to_numeric(
    fund_master["amfi_code"], errors="coerce"
)

nav_history["amfi_code"] = pd.to_numeric(
    nav_history["amfi_code"], errors="coerce"
)

# Extract unique scheme codes
fund_codes = set(fund_master["amfi_code"].dropna())
nav_codes = set(nav_history["amfi_code"].dropna())

# Find matching and missing codes
matching_codes = fund_codes.intersection(nav_codes)
missing_codes = fund_codes - nav_codes

print("\n===== AMFI CODE VALIDATION =====")

print("Total Fund Master schemes:", len(fund_codes))
print("Total NAV scheme codes:", len(nav_codes))
print("Matching scheme codes:", len(matching_codes))
print("Missing scheme codes:", len(missing_codes))

print("\nMissing AMFI Codes:")
print(missing_codes)

# Check duplicate NAV records
duplicate_nav = nav_history.duplicated(
    subset=["amfi_code", "date"]
).sum()

print("\nDuplicate NAV records:", duplicate_nav)

# Check invalid NAV values
invalid_nav = (
    nav_history["nav"].isna() |
    (nav_history["nav"] <= 0)
).sum()

print("Invalid NAV records:", invalid_nav)

# Check invalid dates
parsed_dates = pd.to_datetime(
    nav_history["date"],
    errors="coerce"
)

invalid_dates = parsed_dates.isna().sum()

print("Invalid NAV dates:", invalid_dates)

# Save unmatched codes
output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

pd.DataFrame(
    {"missing_amfi_code": sorted(missing_codes)}
).to_csv(
    output_dir / "missing_amfi_codes.csv",
    index=False
)

print("\nValidation completed!")
