
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Input file
input_file = BASE_DIR / "reports" / "performance_analytics" / "fund_scorecard.csv"

# Output directory
output_dir = BASE_DIR / "reports" / "advanced_analytics"
output_dir.mkdir(parents=True, exist_ok=True)

# Load fund performance data
df = pd.read_csv(input_file)

# Check available columns
print("Available columns:")
print(df.columns.tolist())

# Select recommendation columns
df = df.dropna(subset=["sharpe_ratio"])

# Rank funds by Sharpe ratio
df = df.sort_values(
    by="sharpe_ratio",
    ascending=False
)

# Select top 3 funds
top_funds = df.head(3)

# Save recommendations
output_file = output_dir / "simple_fund_recommender.csv"
top_funds.to_csv(output_file, index=False)

print("\nTop 3 Recommended Funds:")
print(top_funds)

print("\nReport saved successfully:", output_file)
