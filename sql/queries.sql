
-- ============================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS
-- DAY 2: ANALYTICAL SQL QUERIES
-- Database: bluestock_mf.db
-- ============================================================


-- ============================================================
-- QUERY 1: TOP 5 FUNDS BY AUM
-- ============================================================

SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    p.aum_crore
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;


-- ============================================================
-- QUERY 2: AVERAGE NAV PER MONTH
-- ============================================================

SELECT
    strftime('%Y-%m', nav_date) AS month,
    ROUND(AVG(nav), 2) AS average_nav
FROM fact_nav
GROUP BY strftime('%Y-%m', nav_date)
ORDER BY month;


-- ============================================================
-- QUERY 3: SIP YEAR-ON-YEAR GROWTH
-- ============================================================

SELECT
    month,
    sip_inflow_crore,
    ROUND(yoy_growth_pct, 2) AS yoy_growth_pct
FROM fact_sip_industry
ORDER BY month;


-- ============================================================
-- QUERY 4: TRANSACTIONS BY STATE
-- ============================================================

SELECT
    state,
    COUNT(*) AS total_transactions,
    SUM(amount_inr) AS total_transaction_amount,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_transaction_amount DESC;


-- ============================================================
-- QUERY 5: FUNDS WITH EXPENSE RATIO BELOW 1%
-- ============================================================

SELECT
    scheme_name,
    fund_house,
    category,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.00
ORDER BY expense_ratio_pct ASC;


-- ============================================================
-- QUERY 6: TOP 10 FUNDS BY 3-YEAR RETURNS
-- ============================================================

SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    p.return_3yr_pct,
    p.benchmark_3yr_pct,
    p.alpha
FROM dim_fund f
JOIN fact_performance p
    ON f.amfi_code = p.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 10;


-- ============================================================
-- QUERY 7: RISK CATEGORY AND AVERAGE PERFORMANCE
-- ============================================================

SELECT
    risk_grade,
    COUNT(*) AS number_of_funds,
    ROUND(AVG(return_3yr_pct), 2) AS average_3yr_return,
    ROUND(AVG(sharpe_ratio), 2) AS average_sharpe_ratio,
    ROUND(AVG(beta), 2) AS average_beta
FROM fact_performance
GROUP BY risk_grade
ORDER BY average_3yr_return DESC;


-- ============================================================
-- QUERY 8: CATEGORY-WISE MONTHLY INFLOWS
-- ============================================================

SELECT
    month,
    category,
    ROUND(net_inflow_crore, 2) AS net_inflow_crore
FROM fact_category_inflows
ORDER BY month, net_inflow_crore DESC;


-- ============================================================
-- QUERY 9: LATEST AUM BY FUND HOUSE
-- ============================================================

WITH LatestAUM AS (

    SELECT
        fund_house,
        MAX(aum_date) AS latest_date
    FROM fact_aum
    GROUP BY fund_house

)

SELECT
    a.fund_house,
    a.aum_date,
    a.aum_crore,
    a.aum_lakh_crore,
    a.num_schemes
FROM fact_aum a
JOIN LatestAUM l
    ON a.fund_house = l.fund_house
    AND a.aum_date = l.latest_date
ORDER BY a.aum_crore DESC;


-- ============================================================
-- QUERY 10: YEARLY BENCHMARK INDEX PERFORMANCE
-- ============================================================

WITH YearlyPrices AS (

    SELECT
        index_name,
        strftime('%Y', benchmark_date) AS year,
        FIRST_VALUE(close_value) OVER (
            PARTITION BY index_name,
                         strftime('%Y', benchmark_date)
            ORDER BY benchmark_date
        ) AS opening_value,

        LAST_VALUE(close_value) OVER (
            PARTITION BY index_name,
                         strftime('%Y', benchmark_date)
            ORDER BY benchmark_date
            ROWS BETWEEN UNBOUNDED PRECEDING
                     AND UNBOUNDED FOLLOWING
        ) AS closing_value

    FROM fact_benchmark_indices

)

SELECT DISTINCT
    index_name,
    year,
    ROUND(opening_value, 2) AS opening_value,
    ROUND(closing_value, 2) AS closing_value,
    ROUND(
        ((closing_value - opening_value)
        / opening_value) * 100,
        2
    ) AS annual_return_pct

FROM YearlyPrices
ORDER BY year, annual_return_pct DESC;


-- ============================================================
-- END OF ANALYTICAL QUERIES
-- ============================================================
