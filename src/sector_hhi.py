
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Input dataset
input_file = BASE_DIR / "data" / "raw" / "09_portfolio_holdings.csv"

# Output directory
output_dir = BASE_DIR / "reports" / "advanced_analytics"
output_dir.mkdir(parents=True, exist_ok=True)

# Load portfolio holdings
df = pd.read_csv(input_file)

print("Dataset loaded successfully!")
print("Total records:", len(df))

# Remove records with missing sector or weight
df = df.dropna(subset=[
    "amfi_code",
    "sector",
    "weight_pct",
    "portfolio_date"
])

# Keep only positive investment weights
df = df[df["weight_pct"] > 0].copy()

# Step 1: Calculate sector-wise investment
sector_data = (
    df.groupby(
        ["amfi_code", "portfolio_date", "sector"],
        as_index=False
    )["weight_pct"]
    .sum()
)

# Step 2: Calculate total investment weight per fund
sector_data["total_weight_pct"] = (
    sector_data.groupby(
        ["amfi_code", "portfolio_date"]
    )["weight_pct"].transform("sum")
)

# Step 3: Normalize sector weights to 100%
sector_data["sector_share_pct"] = (
    sector_data["weight_pct"] /
    sector_data["total_weight_pct"] * 100
)

# Step 4: Calculate HHI contribution
sector_data["hhi_contribution"] = (
    sector_data["sector_share_pct"] ** 2
)

# Step 5: Calculate HHI for each fund
hhi_summary = (
    sector_data.groupby(
        ["amfi_code", "portfolio_date"]
    )
    .agg(
        hhi_score=("hhi_contribution", "sum"),
        total_sectors=("sector", "nunique"),
        top_sector_share_pct=("sector_share_pct", "max")
    )
    .reset_index()
)

# Step 6: Identify the largest sector
top_sector = (
    sector_data.loc[
        sector_data.groupby(
            ["amfi_code", "portfolio_date"]
        )["sector_share_pct"].idxmax(),
        ["amfi_code", "portfolio_date", "sector"]
    ]
    .rename(columns={"sector": "top_sector"})
)

hhi_summary = hhi_summary.merge(
    top_sector,
    on=["amfi_code", "portfolio_date"],
    how="left"
)

# Step 7: Classify concentration
def classify_hhi(score):
    if score < 1500:
        return "Low Concentration"
    elif score <= 2500:
        return "Moderate Concentration"
    else:
        return "High Concentration"

hhi_summary["concentration_level"] = (
    hhi_summary["hhi_score"].apply(classify_hhi)
)

# Step 8: Save fund-level HHI report
summary_file = output_dir / "sector_hhi_concentration.csv"

hhi_summary.to_csv(summary_file, index=False)

# Step 9: Save sector-wise breakdown
breakdown_file = output_dir / "sector_hhi_breakdown.csv"

sector_data.to_csv(breakdown_file, index=False)

# Display results
print("\nSector HHI Analysis Completed!")

print("\nFund-wise HHI Results:")
print(hhi_summary.head(10).to_string(index=False))

print("\nSector-wise Breakdown:")
print(sector_data.head(10).to_string(index=False))

print("\nReports saved successfully:")
print(summary_file)
print(breakdown_file)
