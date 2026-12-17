
"""
Bluestock MF Capstone
NAV History Dataset Exploration
"""

import pandas as pd

file_path = "data/raw/02_nav_history.csv"

df = pd.read_csv(file_path)

print("\n===== NAV HISTORY EXPLORATION =====")

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nData Types:")
print(df.dtypes)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nFirst Five Records:")
print(df.head())

print("\n===== EXPLORATION COMPLETED =====")
