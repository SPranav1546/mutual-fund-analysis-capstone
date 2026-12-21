
-- ============================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS
-- DAY 2: SQLITE DATABASE SCHEMA
-- ============================================================

PRAGMA foreign_keys = ON;

-- ============================================================
-- 1. DIMENSION: FUND
-- ============================================================

CREATE TABLE IF NOT EXISTS dim_fund (

    amfi_code TEXT PRIMARY KEY,
    fund_house TEXT NOT NULL,
    scheme_name TEXT NOT NULL,
    category TEXT,
    sub_category TEXT,
    plan TEXT,
    launch_date DATE,
    benchmark TEXT,
    expense_ratio_pct REAL,
    exit_load_pct REAL,
    min_sip_amount REAL,
    min_lumpsum_amount REAL,
    fund_manager TEXT,
    risk_category TEXT,
    sebi_category_code TEXT

);

-- ============================================================
-- 2. DIMENSION: FUND HOUSE
-- Supports AMC-level AUM records.
-- ============================================================

CREATE TABLE IF NOT EXISTS dim_fund_house (

    fund_house TEXT PRIMARY KEY

);

-- ============================================================
-- 3. DIMENSION: DATE
-- ============================================================

CREATE TABLE IF NOT EXISTS dim_date (

    date_id INTEGER PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    quarter INTEGER NOT NULL,
    day INTEGER NOT NULL,
    day_name TEXT NOT NULL,
    is_weekday INTEGER NOT NULL

);

-- ============================================================
-- 4. FACT: NAV
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_nav (

    nav_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT NOT NULL,
    nav_date DATE NOT NULL,
    nav REAL NOT NULL,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (nav_date)
        REFERENCES dim_date(full_date),

    UNIQUE (amfi_code, nav_date),

    CHECK (nav > 0)

);

-- ============================================================
-- 5. FACT: INVESTOR TRANSACTIONS
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_transactions (

    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id TEXT NOT NULL,
    transaction_date DATE NOT NULL,
    amfi_code TEXT NOT NULL,
    transaction_type TEXT NOT NULL,
    amount_inr REAL NOT NULL,
    state TEXT,
    city TEXT,
    city_tier TEXT,
    age_group TEXT,
    gender TEXT,
    annual_income_lakh REAL,
    payment_mode TEXT,
    kyc_status TEXT,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (transaction_date)
        REFERENCES dim_date(full_date),

    CHECK (amount_inr > 0),

    CHECK (
        transaction_type IN (
            'SIP',
            'Lumpsum',
            'Redemption'
        )
    ),

    CHECK (
        kyc_status IN (
            'Verified',
            'Pending'
        )
    )

);

-- ============================================================
-- 6. FACT: SCHEME PERFORMANCE
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_performance (

    performance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT NOT NULL,
    scheme_name TEXT,
    fund_house TEXT,
    category TEXT,
    plan TEXT,
    return_1yr_pct REAL,
    return_3yr_pct REAL,
    return_5yr_pct REAL,
    benchmark_3yr_pct REAL,
    alpha REAL,
    beta REAL,
    sharpe_ratio REAL,
    sortino_ratio REAL,
    std_dev_ann_pct REAL,
    max_drawdown_pct REAL,
    aum_crore REAL,
    expense_ratio_pct REAL,
    morningstar_rating INTEGER,
    risk_grade TEXT,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    UNIQUE (amfi_code),

    CHECK (
        expense_ratio_pct BETWEEN 0.1 AND 2.5
    ),

    CHECK (
        morningstar_rating BETWEEN 1 AND 5
    )

);

-- ============================================================
-- 7. FACT: AUM
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_aum (

    aum_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_house TEXT NOT NULL,
    aum_date DATE NOT NULL,
    aum_lakh_crore REAL,
    aum_crore REAL NOT NULL,
    num_schemes INTEGER,

    FOREIGN KEY (fund_house)
        REFERENCES dim_fund_house(fund_house),

    FOREIGN KEY (aum_date)
        REFERENCES dim_date(full_date),

    UNIQUE (fund_house, aum_date)

);

-- ============================================================
-- 8. SUPPORTING FACT: MONTHLY SIP INFLOWS
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_sip_industry (

    sip_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month DATE UNIQUE NOT NULL,
    sip_inflow_crore REAL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh REAL,
    sip_aum_lakh_crore REAL,
    yoy_growth_pct REAL,

    FOREIGN KEY (month)
        REFERENCES dim_date(full_date)

);

-- ============================================================
-- 9. SUPPORTING FACT: CATEGORY INFLOWS
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_category_inflows (

    category_inflow_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month DATE NOT NULL,
    category TEXT NOT NULL,
    net_inflow_crore REAL,

    FOREIGN KEY (month)
        REFERENCES dim_date(full_date),

    UNIQUE (month, category)

);

-- ============================================================
-- 10. SUPPORTING FACT: INDUSTRY FOLIO COUNT
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_industry_folios (

    folio_id INTEGER PRIMARY KEY AUTOINCREMENT,
    month DATE UNIQUE NOT NULL,
    total_folios_crore REAL,
    equity_folios_crore REAL,
    debt_folios_crore REAL,
    hybrid_folios_crore REAL,
    others_folios_crore REAL,

    FOREIGN KEY (month)
        REFERENCES dim_date(full_date)

);

-- ============================================================
-- 11. SUPPORTING FACT: PORTFOLIO HOLDINGS
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_portfolio_holdings (

    holding_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code TEXT NOT NULL,
    stock_symbol TEXT NOT NULL,
    stock_name TEXT,
    sector TEXT,
    weight_pct REAL,
    market_value_cr REAL,
    current_price_inr REAL,
    portfolio_date DATE NOT NULL,

    FOREIGN KEY (amfi_code)
        REFERENCES dim_fund(amfi_code),

    FOREIGN KEY (portfolio_date)
        REFERENCES dim_date(full_date)

);

-- ============================================================
-- 12. SUPPORTING FACT: BENCHMARK INDICES
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_benchmark_indices (

    benchmark_id INTEGER PRIMARY KEY AUTOINCREMENT,
    benchmark_date DATE NOT NULL,
    index_name TEXT NOT NULL,
    close_value REAL NOT NULL,

    FOREIGN KEY (benchmark_date)
        REFERENCES dim_date(full_date),

    UNIQUE (benchmark_date, index_name),

    CHECK (close_value > 0)

);

-- ============================================================
-- 13. INDEXES FOR QUERY PERFORMANCE
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_nav_fund
ON fact_nav(amfi_code);

CREATE INDEX IF NOT EXISTS idx_nav_date
ON fact_nav(nav_date);

CREATE INDEX IF NOT EXISTS idx_transactions_fund
ON fact_transactions(amfi_code);

CREATE INDEX IF NOT EXISTS idx_transactions_date
ON fact_transactions(transaction_date);

CREATE INDEX IF NOT EXISTS idx_transactions_state
ON fact_transactions(state);

CREATE INDEX IF NOT EXISTS idx_aum_date
ON fact_aum(aum_date);

CREATE INDEX IF NOT EXISTS idx_performance_fund
ON fact_performance(amfi_code);

CREATE INDEX IF NOT EXISTS idx_benchmark_date
ON fact_benchmark_indices(benchmark_date);
