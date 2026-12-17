
"""
Bluestock MF Capstone
Fund Master Data Exploration
"""

import pandas as pd

file_path = "data/raw/01_fund_master.csv"

df = pd.read_csv(file_path)

print("\n========== FUND MASTER ANALYSIS ==========")

# 1. Dataset information
print("\nDataset Shape:")
print(df.shape)

print("\nTotal Schemes:")
print(len(df))

# 2. Unique fund houses
print("\nUnique Fund Houses:")
print(df["fund_house"].unique())

print("\nTotal Fund Houses:")
print(df["fund_house"].nunique())

# 3. Categories
print("\nFund Categories:")
print(df["category"].unique())

# 4. Subcategories
print("\nFund Subcategories:")
print(df["sub_category"].unique())

# 5. Risk categories
print("\nRisk Categories:")
print(df["risk_category"].unique())

# 6. Plans
print("\nInvestment Plans:")
print(df["plan"].unique())

# 7. Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 8. Duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# 9. Duplicate AMFI codes
print("\nDuplicate AMFI Codes:")
print(df["amfi_code"].duplicated().sum())

# 10. Data preview
print("\nFirst Five Records:")
print(df.head())

print("\n========== EXPLORATION COMPLETED ==========")
