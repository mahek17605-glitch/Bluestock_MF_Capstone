
-- DAY 2: ANALYTICAL SQL QUERIES
-- Bluestock Mutual Fund Analytics

-- 1. Top 5 funds by AUM
SELECT scheme_name, aum_crore
FROM fact_performance
ORDER BY aum_crore DESC
LIMIT 5;


-- 2. Average NAV per month
SELECT
    substr(date, 1, 7) AS month,
    ROUND(AVG(nav), 2) AS average_nav
FROM fact_nav
GROUP BY month
ORDER BY month;


-- 3. SIP Year-on-Year growth
SELECT
    month,
    sip_inflow_crore,
    yoy_growth_pct
FROM fact_sip
ORDER BY month;


-- 4. Transactions by state
SELECT
    state,
    COUNT(*) AS total_transactions
FROM fact_transactions
GROUP BY state
ORDER BY total_transactions DESC;


-- 5. Funds with expense ratio below 1%
SELECT
    scheme_name,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct;


-- 6. Transactions by transaction type
SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    SUM(amount_inr) AS total_amount
FROM fact_transactions
GROUP BY transaction_type;


-- 7. AUM by fund house
SELECT
    fund_house,
    SUM(aum_crore) AS total_aum
FROM fact_aum
GROUP BY fund_house
ORDER BY total_aum DESC;


-- 8. Average 3-year returns by category
SELECT
    d.category,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_return
FROM fact_performance p
JOIN dim_fund d
ON p.amfi_code = d.amfi_code
GROUP BY d.category
ORDER BY avg_return DESC;


-- 9. Investor count by age group
SELECT
    age_group,
    COUNT(DISTINCT investor_id) AS investor_count
FROM fact_transactions
GROUP BY age_group
ORDER BY investor_count DESC;


-- 10. KYC status distribution
SELECT
    kyc_status,
    COUNT(*) AS total_records
FROM fact_transactions
GROUP BY kyc_status;
