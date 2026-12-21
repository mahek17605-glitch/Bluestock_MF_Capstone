
# Bluestock Mutual Fund Analytics
# Data Dictionary

## 1. dim_fund
Contains mutual fund scheme information.

| Column | Description |
|---|---|
| amfi_code | Unique AMFI scheme code |
| fund_house | Mutual fund company |
| scheme_name | Scheme name |
| category | Fund category |
| sub_category | Fund subcategory |
| plan | Regular or Direct |
| launch_date | Scheme launch date |
| benchmark | Benchmark index |
| expense_ratio_pct | Expense ratio |
| exit_load_pct | Exit load |
| min_sip_amount | Minimum SIP |
| min_lumpsum_amount | Minimum investment |
| fund_manager | Fund manager |
| risk_category | Risk level |
| sebi_category_code | SEBI category code |

## 2. fact_nav
Contains daily NAV information.

| Column | Description |
|---|---|
| amfi_code | AMFI scheme code |
| date | NAV date |
| nav | Net Asset Value |

## 3. fact_aum
Contains fund house AUM information.

| Column | Description |
|---|---|
| date | Reporting date |
| fund_house | Fund house |
| aum_lakh_crore | AUM in lakh crore |
| aum_crore | AUM in crore |
| num_schemes | Number of schemes |

## 4. fact_sip
Contains monthly SIP information.

| Column | Description |
|---|---|
| month | Reporting month |
| sip_inflow_crore | SIP inflow |
| active_sip_accounts_crore | Active accounts |
| new_sip_accounts_lakh | New accounts |
| sip_aum_lakh_crore | SIP AUM |
| yoy_growth_pct | Year-on-year growth |

## 5. fact_transactions
Contains investor transaction details.

| Column | Description |
|---|---|
| investor_id | Investor identifier |
| transaction_date | Transaction date |
| amfi_code | AMFI scheme code |
| transaction_type | SIP, Lumpsum, Redemption |
| amount_inr | Transaction amount |
| state | Investor state |
| city | Investor city |
| city_tier | City classification |
| age_group | Investor age group |
| gender | Investor gender |
| annual_income_lakh | Annual income |
| payment_mode | Payment method |
| kyc_status | KYC verification status |

## 6. fact_performance
Contains scheme performance metrics.

| Column | Description |
|---|---|
| amfi_code | AMFI scheme code |
| return_1yr_pct | One-year return |
| return_3yr_pct | Three-year return |
| return_5yr_pct | Five-year return |
| benchmark_3yr_pct | Benchmark return |
| alpha | Excess return measure |
| beta | Market sensitivity |
| sharpe_ratio | Risk-adjusted return |
| sortino_ratio | Downside risk-adjusted return |
| std_dev_ann_pct | Annualized volatility |
| max_drawdown_pct | Maximum drawdown |
| aum_crore | Scheme AUM |
| expense_ratio_pct | Expense ratio |
| morningstar_rating | Fund rating |
| risk_grade | Risk classification |

## 7. fact_holdings
Contains portfolio stock holdings.

| Column | Description |
|---|---|
| amfi_code | AMFI scheme code |
| stock_symbol | Stock symbol |
| stock_name | Company name |
| sector | Industry sector |
| weight_pct | Portfolio weight |
| market_value_cr | Market value |
| current_price_inr | Current stock price |
| portfolio_date | Portfolio date |

## 8. fact_benchmark
Contains benchmark index data.

| Column | Description |
|---|---|
| date | Index date |
| index_name | Benchmark name |
| close_value | Closing value |

## 9. category_inflows
Contains category-wise net inflows.

| Column | Description |
|---|---|
| month | Reporting month |
| category | Fund category |
| net_inflow_crore | Net inflow |

## 10. industry_folio_count
Contains mutual fund industry folio statistics.

| Column | Description |
|---|---|
| month | Reporting month |
| total_folios_crore | Total folios |
| equity_folios_crore | Equity folios |
| debt_folios_crore | Debt folios |
| hybrid_folios_crore | Hybrid folios |
| others_folios_crore | Other folios |
