import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from scipy import stats
from pathlib import Path

# Project location
PROJECT_DIR = Path(__file__).resolve().parent

# Dataset locations
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

# Output location
OUTPUT_DIR = PROJECT_DIR / "reports" / "performance_analytics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("MF ANALYTICS PLATFORM - DAY 3")
print("FUND PERFORMANCE ANALYTICS")
print("=" * 60)

# Check processed datasets
print("\nPROCESSED DATASETS")

csv_files = list(PROCESSED_DIR.glob("*.csv"))

for file in csv_files:

    df = pd.read_csv(file)

    print("\nFile:", file.name)
    print("Shape:", df.shape)
    print("Columns:", df.columns.tolist())

    print("\nFirst 3 rows:")
    print(df.head(3))

# Check raw datasets
print("\nRAW DATASETS")

for file in RAW_DIR.glob("*.csv"):
    print(file.name)

print("\nDataset inspection completed!")

# ==========================================
# STEP 2: CALCULATE DAILY RETURNS
# ==========================================

print("\nSTEP 2: DAILY RETURNS CALCULATION")

# Load cleaned NAV dataset
nav_file = PROCESSED_DIR / "02_nav_history_clean.csv"

nav_df = pd.read_csv(nav_file)

# Convert date into datetime format
nav_df["date"] = pd.to_datetime(nav_df["date"])

# Convert NAV into numeric format
nav_df["nav"] = pd.to_numeric(nav_df["nav"], errors="coerce")

# Remove missing values
nav_df = nav_df.dropna(subset=["amfi_code", "date", "nav"])

# Remove duplicate scheme-date records
nav_df = nav_df.drop_duplicates(
    subset=["amfi_code", "date"]
)

# Sort by scheme and date
nav_df = nav_df.sort_values(
    ["amfi_code", "date"]
).copy()

# Calculate daily returns separately for each scheme
nav_df["daily_return"] = (
    nav_df.groupby("amfi_code")["nav"].pct_change()
)

# Calculate daily return percentage
nav_df["daily_return_pct"] = (
    nav_df["daily_return"] * 100
)

# Save calculated results
daily_returns_file = OUTPUT_DIR / "daily_returns.csv"

nav_df.to_csv(daily_returns_file, index=False)

# Display results
print("\nDaily Returns Preview:")

print(
    nav_df[
        ["amfi_code", "date", "nav", "daily_return", "daily_return_pct"]
    ].head(10)
)

print("\nTotal Schemes:", nav_df["amfi_code"].nunique())

print("Total Records:", len(nav_df))

print("Daily Returns Saved:", daily_returns_file)

print("\nSTEP 2 COMPLETED SUCCESSFULLY!")

# ==========================================
# STEP 3: CAGR CALCULATION
# ==========================================

print("\n" + "=" * 60)
print("STEP 3: CAGR CALCULATION")
print("=" * 60)

# Function to calculate CAGR

# Function to calculate CAGR using 252 trading days
def calculate_cagr(group, years):

    group = group.sort_values("date").reset_index(drop=True)

    # Latest available NAV
    latest = group.iloc[-1]
    end_date = latest["date"]
    end_nav = latest["nav"]

    # Target starting date
    target_date = end_date - pd.DateOffset(years=years)

    # Find nearest available NAV date
    differences = (group["date"] - target_date).abs()
    start_index = differences.idxmin()
    start = group.loc[start_index]

    start_date = start["date"]
    start_nav = start["nav"]

    # Check data availability
    if abs((start_date - target_date).days) > 7:
        return np.nan

    if start_nav <= 0 or end_nav <= 0:
        return np.nan

    # Calculate trading periods
    trading_days = len(group.loc[start_index:]) - 1

    if trading_days <= 0:
        return np.nan

    # Convert trading days into years (252 trading days per year)
    actual_years = trading_days / 252

    # CAGR calculation
    cagr = ((end_nav / start_nav) ** (1 / actual_years) - 1) * 100

    return round(cagr, 2)



# Calculate CAGR for each mutual fund
cagr_results = []

for amfi_code, group in nav_df.groupby("amfi_code"):

    group = group.sort_values("date")

    latest_date = group["date"].max()

    result = {
        "amfi_code": amfi_code,
        "latest_date": latest_date,
        "CAGR_1Y_pct": calculate_cagr(group, 1),
        "CAGR_3Y_pct": calculate_cagr(group, 3),
        "CAGR_5Y_pct": calculate_cagr(group, 5)
    }

    cagr_results.append(result)


# Create CAGR DataFrame
cagr_df = pd.DataFrame(cagr_results)

# Save CAGR results
cagr_file = OUTPUT_DIR / "cagr_comparison.csv"

cagr_df.to_csv(cagr_file, index=False)

# Display results
print("\nCAGR Comparison Table:\n")

print(cagr_df.to_string(index=False))

print("\nTotal Funds:", len(cagr_df))

print("\nAvailable 1Y CAGR:", cagr_df["CAGR_1Y_pct"].notna().sum())
print("Available 3Y CAGR:", cagr_df["CAGR_3Y_pct"].notna().sum())
print("Available 5Y CAGR:", cagr_df["CAGR_5Y_pct"].notna().sum())

print("\nCAGR file saved successfully:")
print(cagr_file)

print("\nSTEP 3 COMPLETED!")

# ==========================================
# STEP 4: SHARPE RATIO CALCULATION
# ==========================================

print("\n" + "=" * 60)
print("STEP 4: SHARPE RATIO CALCULATION")
print("=" * 60)

# Annual risk-free rate
RISK_FREE_RATE = 0.065

# Convert annual risk-free rate to daily rate
DAILY_RF = (1 + RISK_FREE_RATE) ** (1 / 252) - 1

# Store Sharpe Ratio results
sharpe_results = []

# Calculate for each mutual fund
for amfi_code, group in nav_df.groupby("amfi_code"):

    returns = group["daily_return"].dropna()

    # Calculate average daily return
    avg_return = returns.mean()

    # Calculate standard deviation
    std_return = returns.std()

    # Calculate Sharpe Ratio
    if std_return > 0 and len(returns) > 1:

        sharpe = (
            (avg_return - DAILY_RF)
            / std_return
        ) * np.sqrt(252)

    else:
        sharpe = np.nan

    sharpe_results.append({
        "amfi_code": amfi_code,
        "average_daily_return": avg_return,
        "daily_std_dev": std_return,
        "sharpe_ratio": sharpe
    })


# Create DataFrame
sharpe_df = pd.DataFrame(sharpe_results)

# Rank funds (higher Sharpe is better)
sharpe_df["sharpe_rank"] = (
    sharpe_df["sharpe_ratio"]
    .rank(ascending=False, method="min")
)

# Sort by rank
sharpe_df = sharpe_df.sort_values(
    "sharpe_rank"
)

# Save results
sharpe_file = OUTPUT_DIR / "sharpe_ratio.csv"

sharpe_df.to_csv(sharpe_file, index=False)

# Display results
print("\nSharpe Ratio Ranking:\n")

print(sharpe_df.head(40).to_string(index=False))

print("\nTotal Funds:", len(sharpe_df))

print("\nResults saved:", sharpe_file)

print("\nSTEP 4 COMPLETED SUCCESSFULLY!")


# ==========================================
# STEP 5: SORTINO RATIO CALCULATION
# ==========================================

print("\n" + "=" * 60)
print("STEP 5: SORTINO RATIO CALCULATION")
print("=" * 60)

# Annual risk-free rate
RISK_FREE_RATE = 0.065

# Convert annual risk-free rate to daily
DAILY_RF = (1 + RISK_FREE_RATE) ** (1 / 252) - 1

# Store results
sortino_results = []

# Calculate Sortino for each fund
for amfi_code, group in nav_df.groupby("amfi_code"):

    returns = group["daily_return"].dropna()

    # Average daily return
    avg_return = returns.mean()

    # Select negative return days
    downside_returns = returns[returns < 0]

    # Calculate downside deviation
    downside_deviation = np.sqrt(
        np.mean(downside_returns ** 2)
    ) if len(downside_returns) > 0 else np.nan

    # Calculate Sortino Ratio
    if pd.notna(downside_deviation) and downside_deviation > 0:

        sortino = (
            (avg_return - DAILY_RF)
            / downside_deviation
        ) * np.sqrt(252)

    else:
        sortino = np.nan

    sortino_results.append({
        "amfi_code": amfi_code,
        "average_daily_return": avg_return,
        "downside_deviation": downside_deviation,
        "sortino_ratio": sortino
    })


# Create DataFrame
sortino_df = pd.DataFrame(sortino_results)

# Rank funds (higher Sortino is better)
sortino_df["sortino_rank"] = (
    sortino_df["sortino_ratio"]
    .rank(ascending=False, method="min")
)

# Sort results
sortino_df = sortino_df.sort_values(
    "sortino_rank"
)

# Save results
sortino_file = OUTPUT_DIR / "sortino_ratio.csv"

sortino_df.to_csv(sortino_file, index=False)

# Display results
print("\nSortino Ratio Ranking:\n")

print(sortino_df.to_string(index=False))

print("\nTotal Funds:", len(sortino_df))

print("\nResults saved:", sortino_file)

print("\nSTEP 5 COMPLETED SUCCESSFULLY!")

# ==========================================
# STEP 6: ALPHA AND BETA CALCULATION
# ==========================================

print("\n" + "=" * 60)
print("STEP 6: ALPHA AND BETA CALCULATION")
print("=" * 60)

# Load benchmark dataset
benchmark_file = RAW_DIR / "10_benchmark_indices.csv"

benchmark_df = pd.read_csv(benchmark_file)

# Select NIFTY100 benchmark
benchmark_df = benchmark_df[
    benchmark_df["index_name"] == "NIFTY100"
].copy()

# Convert columns
benchmark_df["date"] = pd.to_datetime(
    benchmark_df["date"]
)

benchmark_df["close_value"] = pd.to_numeric(
    benchmark_df["close_value"],
    errors="coerce"
)

# Clean and sort benchmark data
benchmark_df = benchmark_df.dropna(
    subset=["date", "close_value"]
)

benchmark_df = benchmark_df.sort_values("date")

benchmark_df = benchmark_df.drop_duplicates(
    subset=["date"]
)

# Calculate benchmark daily returns
benchmark_df["benchmark_return"] = (
    benchmark_df["close_value"].pct_change()
)

# Keep required columns
benchmark_returns = benchmark_df[
    ["date", "benchmark_return"]
].dropna()

# Store Alpha and Beta results
alpha_beta_results = []

# Calculate for every mutual fund
for amfi_code, group in nav_df.groupby("amfi_code"):

    # Select fund returns
    fund_returns = group[
        ["date", "daily_return"]
    ].copy()

    # Match fund and benchmark dates
    merged_df = pd.merge(
        fund_returns,
        benchmark_returns,
        on="date",
        how="inner"
    )

    merged_df = merged_df.dropna()

    # Linear regression
    if len(merged_df) >= 30:

        regression = stats.linregress(
            merged_df["benchmark_return"],
            merged_df["daily_return"]
        )

        # Calculate Alpha and Beta
        alpha_daily = regression.intercept

        alpha_annual = alpha_daily * 252

        beta = regression.slope

        r_squared = regression.rvalue ** 2

    else:

        alpha_daily = np.nan
        alpha_annual = np.nan
        beta = np.nan
        r_squared = np.nan

    # Store results
    alpha_beta_results.append({

        "amfi_code": amfi_code,

        "alpha_daily": alpha_daily,

        "alpha_annual_pct": alpha_annual * 100,

        "beta": beta,

        "r_squared": r_squared,

        "observations": len(merged_df)

    })


# Create results DataFrame
alpha_beta_df = pd.DataFrame(
    alpha_beta_results
)

# Rank funds by annual Alpha
alpha_beta_df["alpha_rank"] = (
    alpha_beta_df["alpha_annual_pct"]
    .rank(ascending=False, method="min")
)

# Save results
alpha_beta_file = OUTPUT_DIR / "alpha_beta.csv"

alpha_beta_df.to_csv(
    alpha_beta_file,
    index=False
)

# Display results
print("\nALPHA AND BETA RESULTS:\n")

print(
    alpha_beta_df.to_string(index=False)
)

print("\nTotal Funds:", len(alpha_beta_df))

print("\nBenchmark Used: NIFTY100")

print("\nSaved File:", alpha_beta_file)

print("\nSTEP 6 COMPLETED SUCCESSFULLY!")


# ==========================================
# STEP 7: MAXIMUM DRAWDOWN CALCULATION
# ==========================================

print("\n" + "=" * 60)
print("STEP 7: MAXIMUM DRAWDOWN CALCULATION")
print("=" * 60)

# Store results
drawdown_results = []

# Calculate maximum drawdown for each fund
for amfi_code, group in nav_df.groupby("amfi_code"):

    # Sort NAV data by date
    group = group.sort_values("date").copy()

    # Calculate running maximum NAV
    group["running_max"] = group["nav"].cummax()

    # Calculate drawdown
    group["drawdown"] = (
        group["nav"] / group["running_max"] - 1
    )

    # Find maximum drawdown
    trough_index = group["drawdown"].idxmin()

    trough_row = group.loc[trough_index]

    # Find peak before the trough
    peak_data = group.loc[
        group.index <= trough_index
    ]

    peak_index = peak_data["nav"].idxmax()

    peak_row = group.loc[peak_index]

    # Store results
    drawdown_results.append({

        "amfi_code": amfi_code,

        "max_drawdown_pct": (
            trough_row["drawdown"] * 100
        ),

        "peak_date": peak_row["date"],

        "trough_date": trough_row["date"],

        "peak_nav": peak_row["nav"],

        "trough_nav": trough_row["nav"]

    })


# Create DataFrame
drawdown_df = pd.DataFrame(drawdown_results)

# Rank funds (smaller drawdown is better)
drawdown_df["drawdown_rank"] = (
    drawdown_df["max_drawdown_pct"]
    .rank(ascending=False, method="min")
)

# Sort by drawdown
drawdown_df = drawdown_df.sort_values(
    "max_drawdown_pct",
    ascending=False
)

# Save results
drawdown_file = OUTPUT_DIR / "maximum_drawdown.csv"

drawdown_df.to_csv(
    drawdown_file,
    index=False
)

# Display results
print("\nMAXIMUM DRAWDOWN RESULTS:\n")

print(drawdown_df.to_string(index=False))

print("\nTotal Funds:", len(drawdown_df))

print("\nSaved File:", drawdown_file)

print("\nSTEP 7 COMPLETED SUCCESSFULLY!")


# ==========================================
# STEP 8: FUND SCORECARD AND BENCHMARK CHART
# ==========================================

print("\n" + "=" * 60)
print("STEP 8: FUND SCORECARD AND BENCHMARK CHART")
print("=" * 60)

# ------------------------------------------
# 1. LOAD PERFORMANCE DATA
# ------------------------------------------

performance_df = pd.read_csv(
    PROCESSED_DIR / "07_scheme_performance_clean.csv"
)

sharpe_df = pd.read_csv(
    OUTPUT_DIR / "sharpe_ratio.csv"
)

alpha_beta_df = pd.read_csv(
    OUTPUT_DIR / "alpha_beta.csv"
)

drawdown_df = pd.read_csv(
    OUTPUT_DIR / "maximum_drawdown.csv"
)

# Keep required columns
performance_df = performance_df[
    ["amfi_code", "scheme_name",
     "return_3yr_pct", "expense_ratio_pct"]
].copy()

# ------------------------------------------
# 2. MERGE ALL PERFORMANCE METRICS
# ------------------------------------------

scorecard_df = performance_df.merge(
    sharpe_df[["amfi_code", "sharpe_ratio"]],
    on="amfi_code",
    how="left"
)

scorecard_df = scorecard_df.merge(
    alpha_beta_df[["amfi_code", "alpha_annual_pct"]],
    on="amfi_code",
    how="left"
)

scorecard_df = scorecard_df.merge(
    drawdown_df[["amfi_code", "max_drawdown_pct"]],
    on="amfi_code",
    how="left"
)

# Convert numeric columns
metric_columns = [
    "return_3yr_pct",
    "sharpe_ratio",
    "alpha_annual_pct",
    "expense_ratio_pct",
    "max_drawdown_pct"
]

for col in metric_columns:
    scorecard_df[col] = pd.to_numeric(
        scorecard_df[col],
        errors="coerce"
    )

# ------------------------------------------
# 3. CALCULATE PERFORMANCE RANK SCORES
# ------------------------------------------

# Higher value = better score
scorecard_df["return_score"] = (
    scorecard_df["return_3yr_pct"]
    .rank(pct=True, ascending=True) * 100
)

scorecard_df["sharpe_score"] = (
    scorecard_df["sharpe_ratio"]
    .rank(pct=True, ascending=True) * 100
)

scorecard_df["alpha_score"] = (
    scorecard_df["alpha_annual_pct"]
    .rank(pct=True, ascending=True) * 100
)

# Lower expense ratio = better score
scorecard_df["expense_score"] = (
    scorecard_df["expense_ratio_pct"]
    .rank(pct=True, ascending=False) * 100
)

# Less negative drawdown = better score
scorecard_df["drawdown_score"] = (
    scorecard_df["max_drawdown_pct"]
    .rank(pct=True, ascending=True) * 100
)

# ------------------------------------------
# 4. CALCULATE FINAL SCORE OUT OF 100
# ------------------------------------------

scorecard_df["fund_score"] = (

    0.30 * scorecard_df["return_score"]

    + 0.25 * scorecard_df["sharpe_score"]

    + 0.20 * scorecard_df["alpha_score"]

    + 0.15 * scorecard_df["expense_score"]

    + 0.10 * scorecard_df["drawdown_score"]

)

# Rank funds
scorecard_df["fund_rank"] = (
    scorecard_df["fund_score"]
    .rank(ascending=False, method="min")
)

scorecard_df = scorecard_df.sort_values(
    "fund_rank"
)

# ------------------------------------------
# 5. SAVE FUND SCORECARD
# ------------------------------------------

scorecard_file = OUTPUT_DIR / "fund_scorecard.csv"

scorecard_df.to_csv(
    scorecard_file,
    index=False
)

print("\nTOP 5 MUTUAL FUNDS:\n")

print(
    scorecard_df[
        ["fund_rank", "amfi_code", "scheme_name", "fund_score"]
    ].head(5).to_string(index=False)
)

print("\nFund Scorecard saved:", scorecard_file)

# ------------------------------------------
# 6. BENCHMARK COMPARISON - LAST 3 YEARS
# ------------------------------------------

benchmark_df = pd.read_csv(
    RAW_DIR / "10_benchmark_indices.csv"
)

benchmark_df["date"] = pd.to_datetime(
    benchmark_df["date"]
)

benchmark_df = benchmark_df[
    benchmark_df["index_name"].isin(
        ["NIFTY50", "NIFTY100"]
    )
].copy()

benchmark_df = benchmark_df.sort_values("date")

# Use the latest available benchmark date
latest_date = benchmark_df["date"].max()

start_date = latest_date - pd.DateOffset(years=3)

benchmark_df = benchmark_df[
    (benchmark_df["date"] >= start_date)
    & (benchmark_df["date"] <= latest_date)
].copy()

# ------------------------------------------
# 7. NORMALIZE BENCHMARK VALUES
# ------------------------------------------

benchmark_df["normalized_value"] = (
    benchmark_df.groupby("index_name")["close_value"]
    .transform(lambda x: x / x.iloc[0] * 100)
)

# ------------------------------------------
# 8. PREPARE TOP 5 FUND NAV DATA
# ------------------------------------------

top5 = scorecard_df.head(5)

top5_codes = top5["amfi_code"].astype(str).tolist()

nav_plot = nav_df.copy()

nav_plot["amfi_code"] = (
    nav_plot["amfi_code"].astype(str)
)

nav_plot["date"] = pd.to_datetime(
    nav_plot["date"]
)

nav_plot = nav_plot[
    (nav_plot["amfi_code"].isin(top5_codes))
    & (nav_plot["date"] >= start_date)
    & (nav_plot["date"] <= latest_date)
].copy()

# ------------------------------------------
# 9. CREATE BENCHMARK COMPARISON CHART
# ------------------------------------------

plt.figure(figsize=(14, 7))

# Plot NIFTY50 and NIFTY100
for index_name in ["NIFTY50", "NIFTY100"]:

    temp = benchmark_df[
        benchmark_df["index_name"] == index_name
    ].sort_values("date")

    if not temp.empty:

        plt.plot(
            temp["date"],
            temp["normalized_value"],
            label=index_name,
            linewidth=2.5
        )

# Plot top 5 funds
for _, fund in top5.iterrows():

    code = str(fund["amfi_code"])

    temp = nav_plot[
        nav_plot["amfi_code"] == code
    ].sort_values("date")

    if not temp.empty:

        temp["normalized_value"] = (
            temp["nav"] / temp["nav"].iloc[0] * 100
        )

        plt.plot(
            temp["date"],
            temp["normalized_value"],
            label=fund["scheme_name"],
            linewidth=1.5
        )

plt.title(
    "Top 5 Mutual Funds vs NIFTY50 and NIFTY100 - 3 Years"
)

plt.xlabel("Date")

plt.ylabel("Growth of ₹100")

plt.legend(fontsize=8)

plt.grid(True, alpha=0.3)

plt.tight_layout()

chart_file = OUTPUT_DIR / "benchmark_comparison.png"

plt.savefig(
    chart_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nBenchmark chart saved:", chart_file)

# ------------------------------------------
# 10. CALCULATE TRACKING ERROR
# ------------------------------------------

tracking_results = []

for _, fund in top5.iterrows():

    code = str(fund["amfi_code"])

    fund_data = nav_plot[
        nav_plot["amfi_code"] == code
    ][["date", "nav"]].copy()

    fund_data = fund_data.sort_values("date")

    fund_data["fund_return"] = (
        fund_data["nav"].pct_change()
    )

    for index_name in ["NIFTY50", "NIFTY100"]:

        benchmark_data = benchmark_df[
            benchmark_df["index_name"] == index_name
        ][["date", "close_value"]].copy()

        benchmark_data = benchmark_data.sort_values("date")

        benchmark_data["benchmark_return"] = (
            benchmark_data["close_value"].pct_change()
        )

        comparison = pd.merge(
            fund_data[["date", "fund_return"]],
            benchmark_data[["date", "benchmark_return"]],
            on="date",
            how="inner"
        ).dropna()

        tracking_error = (
            (comparison["fund_return"]
             - comparison["benchmark_return"]).std()
            * np.sqrt(252)
        )

        tracking_results.append({
            "amfi_code": code,
            "scheme_name": fund["scheme_name"],
            "benchmark": index_name,
            "tracking_error_pct": tracking_error * 100
        })

tracking_df = pd.DataFrame(tracking_results)

tracking_file = OUTPUT_DIR / "tracking_error.csv"

tracking_df.to_csv(
    tracking_file,
    index=False
)

print("\nTRACKING ERROR RESULTS:\n")

print(tracking_df.to_string(index=False))

print("\nTracking error saved:", tracking_file)

# ------------------------------------------
# FINAL COMPLETION
# ------------------------------------------

print("\nTotal Funds Scored:", len(scorecard_df))

print("\nSTEP 8 COMPLETED SUCCESSFULLY!")

print("\nALL FUND PERFORMANCE ANALYTICS STEPS COMPLETED!")
