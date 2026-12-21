# BLUESTOCK MUTUAL FUND ANALYTICS
## Data Dictionary and Dataset Documentation

**Project:** Mutual Fund Analytics Capstone Project  
**Organisation:** Bluestock Fintech  
**Database:** SQLite – `bluestock_mf.db`  
**Data Processing:** Python, Pandas and SQLAlchemy  
**Documentation:** Day 2 – Data Cleaning and Database Design

---

# 1. Introduction

This document provides a comprehensive data dictionary for the Bluestock Mutual Fund Analytics project.

The project uses 10 datasets containing information about mutual fund schemes, historical Net Asset Values (NAV), Assets Under Management (AUM), investor transactions, scheme performance, industry trends and benchmark indices.

The datasets are cleaned using Python and Pandas and stored in an SQLite relational database for analytical processing.

The primary objectives of this documentation are:

- Define the structure and purpose of each dataset.
- Document column names and corresponding data types.
- Explain the business meaning of each attribute.
- Identify primary and foreign key relationships.
- Document data sources and data quality considerations.

# 2. Dataset Inventory

The project contains the following 10 datasets:

| No. | Dataset | Records | Columns |
|---|---|---:|---:|
| 1 | Fund Master | 40 | 15 |
| 2 | NAV History | 46,000 | 3 |
| 3 | AUM by Fund House | 90 | 5 |
| 4 | Monthly SIP Inflows | 48 | 6 |
| 5 | Category Inflows | 144 | 3 |
| 6 | Industry Folio Count | 21 | 6 |
| 7 | Scheme Performance | 40 | 19 |
| 8 | Investor Transactions | 32,778 | 13 |
| 9 | Portfolio Holdings | 322 | 8 |
| 10 | Benchmark Indices | 8,050 | 3 |
| | **Total** | **78,775** | |

# 3. Detailed Dataset Documentation

## 3.1 Fund Master

**Source file:** `clean_fund_master.csv`  
**Original file:** `01_fund_master.csv`  
**Records:** 40  
**Columns:** 15

**Description:**

The Fund Master dataset contains the master information of 40 mutual fund schemes from 10 different Asset Management Companies (AMCs).

It provides the basic scheme information required to identify funds and connect them with NAV, performance and transaction records.

| Column | Data Type | Business Definition |
|---|---|---|
| amfi_code | INTEGER / TEXT | Unique AMFI scheme identification code. |
| fund_house | TEXT | Name of the Asset Management Company managing the scheme. |
| scheme_name | TEXT | Official name of the mutual fund scheme. |
| category | TEXT | Broad investment category, such as Equity or Debt. |
| sub_category | TEXT | Specific scheme classification, such as Large Cap, Mid Cap or Small Cap. |
| plan | TEXT | Investment plan classification: Regular or Direct. |
| launch_date | DATE | Date on which the mutual fund scheme was launched. |
| benchmark | TEXT | Benchmark index used to evaluate scheme performance. |
| expense_ratio_pct | REAL | Annual fund management and operating expense expressed as a percentage. |
| exit_load_pct | REAL | Percentage charged when investors redeem units under applicable exit-load conditions. |
| min_sip_amount | INTEGER | Minimum amount required to start a Systematic Investment Plan. |
| min_lumpsum_amount | INTEGER | Minimum amount required for a one-time investment. |
| fund_manager | TEXT | Name of the primary fund manager. |
| risk_category | TEXT | Risk classification associated with the mutual fund scheme. |
| sebi_category_code | TEXT | Internal classification code representing the scheme category. |

**Database mapping:** `dim_fund`

**Primary Key:** `amfi_code`

**Business Applications:**
- Comparing mutual fund schemes.
- Filtering funds by category and fund house.
- Analysing expense ratios and risk categories.
- Connecting investor transactions with scheme information.

---

## 3.2 NAV History

**Source file:** `clean_nav_history.csv`  
**Original file:** `02_nav_history.csv`  
**Records:** 46,000  
**Columns:** 3

**Description:**

The NAV History dataset contains historical daily Net Asset Values of 40 mutual fund schemes.

NAV represents the per-unit value of a mutual fund scheme and is essential for evaluating fund price movements and calculating investment returns.

| Column | Data Type | Business Definition |
|---|---|---|
| amfi_code | INTEGER / TEXT | AMFI code identifying the mutual fund scheme. |
| date | DATE | Date on which the NAV was recorded. |
| nav | REAL | Net Asset Value per unit, expressed in Indian Rupees. |

**Database mapping:** `fact_nav`

**Primary Key:** `nav_id` (database-generated)

**Foreign Keys:**
- `amfi_code` references `dim_fund`.
- `nav_date` references `dim_date`.

**Business Applications:**
- Analysing daily NAV movements.
- Calculating daily and annualised returns.
- Identifying historical growth trends.
- Comparing fund performance over different periods.
- Creating NAV trend visualisations.

**Data Cleaning:**
- Dates converted into standard date format.
- Records sorted by scheme code and date.
- Duplicate scheme-date combinations checked.
- Non-positive NAV values excluded.
- Forward-filling performed within existing observations where applicable, without creating artificial weekend records.

---

## 3.3 AUM by Fund House

**Source file:** `clean_aum_by_fund_house.csv`  
**Original file:** `03_aum_by_fund_house.csv`  
**Records:** 90  
**Columns:** 5

**Description:**

This dataset tracks quarterly Assets Under Management across 10 mutual fund houses.

AUM represents the total market value of assets managed by a fund house.

| Column | Data Type | Business Definition |
|---|---|---|
| date | DATE | Reporting date for the AUM information. |
| fund_house | TEXT | Name of the Asset Management Company. |
| aum_lakh_crore | REAL | Total assets managed, expressed in lakh crore rupees. |
| aum_crore | INTEGER | Total assets managed, expressed in crore rupees. |
| num_schemes | INTEGER | Number of mutual fund schemes managed by the fund house. |

**Database mapping:** `fact_aum`

**Foreign Keys:**
- `fund_house` references `dim_fund_house`.
- `aum_date` references `dim_date`.

**Business Applications:**
- Comparing AMC market size.
- Tracking quarterly AUM growth.
- Identifying leading fund houses.
- Evaluating the expansion of the mutual fund industry.

---

## 3.4 Monthly SIP Inflows

**Source file:** `clean_monthly_sip_inflows.csv`  
**Original file:** `04_monthly_sip_inflows.csv`  
**Records:** 48  
**Columns:** 6

**Description:**

This dataset contains monthly information about Systematic Investment Plan contributions and account activity.

It helps understand the growth of SIP investments and participation in the mutual fund industry.

| Column | Data Type | Business Definition |
|---|---|---|
| month | DATE / TEXT | Month corresponding to the SIP information. |
| sip_inflow_crore | INTEGER / REAL | Total SIP contributions received during the month, in crore rupees. |
| active_sip_accounts_crore | REAL | Number of actively contributing SIP accounts, in crore. |
| new_sip_accounts_lakh | REAL | Number of newly registered SIP accounts, in lakh. |
| sip_aum_lakh_crore | REAL | Total SIP assets under management, in lakh crore rupees. |
| yoy_growth_pct | REAL | Year-on-year percentage growth in SIP inflows. |

**Database mapping:** `fact_sip_industry`

**Foreign Key:** `month` references `dim_date`.

**Business Applications:**
- Analysing SIP contribution trends.
- Measuring investor participation.
- Calculating annual SIP growth.
- Monitoring the expansion of systematic investing.

**Data Quality Note:**

The first 12 observations contain missing YoY growth values because previous-year comparison data is unavailable. These values are retained rather than incorrectly replaced with zero.

---

## 3.5 Category Inflows

**Source file:** `clean_category_inflows.csv`  
**Original file:** `05_category_inflows.csv`  
**Records:** 144  
**Columns:** 3

**Description:**

The Category Inflows dataset records monthly net investment flows across different mutual fund categories.

It helps identify which categories attract investment and which experience withdrawals.

| Column | Data Type | Business Definition |
|---|---|---|
| month | DATE / TEXT | Month corresponding to the investment flow. |
| category | TEXT | Mutual fund category, such as Large Cap, Mid Cap, Small Cap or Liquid. |
| net_inflow_crore | REAL | Net investment amount received by the category, in crore rupees. |

**Database mapping:** `fact_category_inflows`

**Foreign Key:** `month` references `dim_date`.

**Business Applications:**
- Comparing category-wise investment flows.
- Identifying popular investment categories.
- Tracking monthly inflow and outflow patterns.
- Understanding investor preferences.

---

## 3.6 Industry Folio Count

**Source file:** `clean_industry_folio_count.csv`  
**Original file:** `06_industry_folio_count.csv`  
**Records:** 21  
**Columns:** 6

**Description:**

This dataset contains information about the number of mutual fund folios across the Indian mutual fund industry.

A folio represents an investor account maintained with a mutual fund house.

| Column | Data Type | Business Definition |
|---|---|---|
| month | DATE / TEXT | Reporting month for folio statistics. |
| total_folios_crore | REAL | Total number of mutual fund folios, in crore. |
| equity_folios_crore | REAL | Number of equity mutual fund folios, in crore. |
| debt_folios_crore | REAL | Number of debt mutual fund folios, in crore. |
| hybrid_folios_crore | REAL | Number of hybrid mutual fund folios, in crore. |
| others_folios_crore | REAL | Number of folios belonging to other fund categories, in crore. |

**Database mapping:** `fact_industry_folios`

**Foreign Key:** `month` references `dim_date`.

**Business Applications:**
- Measuring investor participation.
- Tracking growth in mutual fund accounts.
- Comparing equity, debt and hybrid participation.
- Understanding long-term industry expansion.

---

## 3.7 Scheme Performance

**Source file:** `clean_scheme_performance.csv`  
**Original file:** `07_scheme_performance.csv`  
**Records:** 40  
**Columns:** 19

**Description:**

The Scheme Performance dataset contains return and risk-related measurements for individual mutual fund schemes.

It allows investors and analysts to compare fund performance against benchmarks and evaluate risk-adjusted returns.

| Column | Data Type | Business Definition |
|---|---|---|
| amfi_code | INTEGER / TEXT | Unique AMFI scheme identification code. |
| scheme_name | TEXT | Name of the mutual fund scheme. |
| fund_house | TEXT | Asset Management Company managing the scheme. |
| category | TEXT | Broad investment category. |
| plan | TEXT | Regular or Direct investment plan. |
| return_1yr_pct | REAL | One-year absolute return percentage. |
| return_3yr_pct | REAL | Three-year compounded annual growth rate. |
| return_5yr_pct | REAL | Five-year compounded annual growth rate. |
| benchmark_3yr_pct | REAL | Three-year compounded annual growth rate of the benchmark. |
| alpha | REAL | Difference between scheme return and benchmark return. |
| beta | REAL | Sensitivity of scheme returns to market movements. |
| sharpe_ratio | REAL | Risk-adjusted return measurement considering total volatility. |
| sortino_ratio | REAL | Risk-adjusted return measurement considering downside volatility. |
| std_dev_ann_pct | REAL | Annualised standard deviation of returns, expressed as a percentage. |
| max_drawdown_pct | REAL | Maximum observed peak-to-trough decline, expressed as a percentage. |
| aum_crore | INTEGER | Scheme-level assets under management, in crore rupees. |
| expense_ratio_pct | REAL | Annual expense ratio of the scheme. |
| morningstar_rating | INTEGER | Scheme rating on a scale of 1 to 5 stars. |
| risk_grade | TEXT | Risk classification of the mutual fund scheme. |

**Database mapping:** `fact_performance`

**Primary Key:** `performance_id` (database-generated)

**Foreign Key:** `amfi_code` references `dim_fund`.

**Business Applications:**
- Ranking mutual funds by historical returns.
- Comparing returns with benchmarks.
- Analysing risk-adjusted performance.
- Evaluating volatility and maximum drawdown.
- Identifying funds with favourable performance characteristics.

**Data Quality Checks:**
- Return values checked for numeric validity.
- Expense ratios checked against the 0.1%–2.5% validation range.
- Sharpe ratios checked for negative values.
- Morningstar ratings validated against the 1–5 range.

---

## 3.8 Investor Transactions

**Source file:** `clean_investor_transactions.csv`  
**Original file:** `08_investor_transactions.csv`  
**Records:** 32,778  
**Columns:** 13

**Description:**

This dataset contains investor-level mutual fund transaction records.

It captures investment behaviour across different transaction types, geographic locations, demographic groups and payment methods.

| Column | Data Type | Business Definition |
|---|---|---|
| investor_id | TEXT | Unique identifier assigned to an investor. |
| transaction_date | DATE | Date on which the transaction occurred. |
| amfi_code | INTEGER / TEXT | AMFI code of the mutual fund scheme involved. |
| transaction_type | TEXT | Type of transaction: SIP, Lumpsum or Redemption. |
| amount_inr | INTEGER | Transaction amount in Indian Rupees. |
| state | TEXT | Indian state associated with the investor. |
| city | TEXT | City associated with the investor. |
| city_tier | TEXT | Investor city classification: T30 or B30. |
| age_group | TEXT | Investor age group. |
| gender | TEXT | Gender category recorded in the dataset. |
| annual_income_lakh | REAL | Investor's annual income, in lakh rupees. |
| payment_mode | TEXT | Payment method, such as UPI, Net Banking, Mandate or Cheque. |
| kyc_status | TEXT | Know Your Customer verification status: Verified or Pending. |

**Database mapping:** `fact_transactions`

**Primary Key:** `transaction_id` (database-generated)

**Foreign Keys:**
- `amfi_code` references `dim_fund`.
- `transaction_date` references `dim_date`.

**Business Applications:**
- Analysing SIP, Lumpsum and Redemption patterns.
- Comparing transactions across states and cities.
- Studying investment behaviour across age groups.
- Analysing payment method preferences.
- Understanding KYC verification distribution.

**Data Quality Checks:**
- Transaction types standardised.
- Transaction amounts validated as positive.
- Dates converted into a standard date format.
- KYC status values checked against accepted categories.

**Data Authenticity Note:**

Investor transaction records are synthetically generated for educational and analytical purposes. Their geographic, demographic and behavioural distributions are designed to resemble patterns observed in the Indian mutual fund industry.

---

## 3.9 Portfolio Holdings

**Source file:** `clean_portfolio_holdings.csv`  
**Original file:** `09_portfolio_holdings.csv`  
**Records:** 322  
**Columns:** 8

**Description:**

The Portfolio Holdings dataset contains information about the underlying stocks held by selected mutual fund schemes.

It provides details about stock allocation, sector exposure and market value.

| Column | Data Type | Business Definition |
|---|---|---|
| amfi_code | INTEGER / TEXT | AMFI scheme code identifying the mutual fund. |
| stock_symbol | TEXT | Exchange trading symbol of the stock. |
| stock_name | TEXT | Full name of the company or security. |
| sector | TEXT | Industry sector to which the stock belongs. |
| weight_pct | REAL | Percentage allocation of the stock within the scheme portfolio. |
| market_value_cr | REAL | Market value of the holding, in crore rupees. |
| current_price_inr | REAL | Recorded stock price in Indian Rupees. |
| portfolio_date | DATE | Reporting date of the portfolio holdings. |

**Database mapping:** `fact_portfolio_holdings`

**Primary Key:** `holding_id` (database-generated)

**Foreign Keys:**
- `amfi_code` references `dim_fund`.
- `portfolio_date` references `dim_date`.

**Business Applications:**
- Analysing stock-level fund exposure.
- Comparing portfolio allocations.
- Studying sector concentration.
- Identifying commonly held stocks.
- Understanding portfolio diversification.

---

## 3.10 Benchmark Indices

**Source file:** `clean_benchmark_indices.csv`  
**Original file:** `10_benchmark_indices.csv`  
**Records:** 8,050  
**Columns:** 3

**Description:**

The Benchmark Indices dataset contains historical closing values of selected market indices.

These values are used to compare mutual fund performance against broader financial market movements.

| Column | Data Type | Business Definition |
|---|---|---|
| date | DATE | Date on which the benchmark index value was recorded. |
| index_name | TEXT | Name or identifier of the benchmark index. |
| close_value | REAL | Closing value of the benchmark index on the recorded date. |

**Database mapping:** `fact_benchmark_indices`

**Primary Key:** `benchmark_id` (database-generated)

**Foreign Key:** `benchmark_date` references `dim_date`.

**Business Applications:**
- Comparing mutual fund returns with market indices.
- Measuring benchmark performance.
- Analysing historical index movements.
- Calculating annual benchmark returns.
- Supporting Alpha and Beta analysis.

# 4. Database Schema and Relationships

The project uses a relational database structure based on dimension and fact tables.

## 4.1 Dimension Tables

| Table | Primary Key | Purpose |
|---|---|---|
| dim_fund | amfi_code | Stores mutual fund scheme information. |
| dim_fund_house | fund_house | Stores unique AMC information. |
| dim_date | date_id | Stores calendar attributes and reporting dates. |

## 4.2 Core Fact Tables

| Table | Primary Key | Foreign Key |
|---|---|---|
| fact_nav | nav_id | amfi_code, nav_date |
| fact_transactions | transaction_id | amfi_code, transaction_date |
| fact_performance | performance_id | amfi_code |
| fact_aum | aum_id | fund_house, aum_date |

## 4.3 Supporting Fact Tables

| Table | Primary Key | Purpose |
|---|---|---|
| fact_sip_industry | sip_id | Monthly SIP industry information. |
| fact_category_inflows | category_inflow_id | Category-wise investment flows. |
| fact_industry_folios | folio_id | Industry folio statistics. |
| fact_portfolio_holdings | holding_id | Scheme-level stock holdings. |
| fact_benchmark_indices | benchmark_id | Historical benchmark values. |

# 5. Data Sources and References

The project datasets use information from the following sources:

| Source | Website / API | Information |
|---|---|---|
| AMFI India | https://www.amfiindia.com/ | NAV, AUM, SIP, folio and industry information. |
| MFAPI | https://api.mfapi.in/ | Historical mutual fund NAV data. |
| MF Data | https://mfdata.in/ | Scheme information and expense ratio references. |
| NSE India | https://www.nseindia.com/ | Benchmark index information. |
| BSE India | https://www.bseindia.com/ | Market index information. |
| AMFI Monthly Notes | https://www.amfiindia.com/research-information/amfi-monthly | Monthly SIP and category flow information. |

**Data Authenticity and Limitations:**

The project combines publicly sourced mutual fund information with generated analytical records.

AMFI codes, fund names, fund houses, benchmark references and selected financial information are based on public sources.

Historical NAV values are anchored to real market values, with simulated forward observations where specified in the supplied project dataset.

Investor transactions are synthetically generated for educational purposes.

Therefore, analytical outputs should be interpreted as project analysis rather than verified live investment recommendations.

# 6. Data Cleaning and Quality Summary

All 10 datasets were processed using Python and Pandas.

The following checks were performed:

1. Missing value identification.
2. Duplicate record detection.
3. Date format standardisation.
4. Numeric data validation.
5. Transaction type standardisation.
6. KYC status validation.
7. Positive NAV validation.
8. Expense ratio anomaly checks.
9. Portfolio holding weight validation.
10. Transaction amount validation.

## 6.1 Cleaning Results

| Dataset | Original Rows | Cleaned Rows | Duplicates Removed |
|---|---:|---:|---:|
| Fund Master | 40 | 40 | 0 |
| NAV History | 46,000 | 46,000 | 0 |
| AUM by Fund House | 90 | 90 | 0 |
| Monthly SIP Inflows | 48 | 48 | 0 |
| Category Inflows | 144 | 144 | 0 |
| Industry Folio Count | 21 | 21 | 0 |
| Scheme Performance | 40 | 40 | 0 |
| Investor Transactions | 32,778 | 32,778 | 0 |
| Portfolio Holdings | 322 | 322 | 0 |
| Benchmark Indices | 8,050 | 8,050 | 0 |
| **Total** | **78,775** | **78,775** | **0** |

The 12 missing YoY growth values in Monthly SIP Inflows were retained because prior-year comparison observations were unavailable.

# 7. Conclusion

The data dictionary provides a structured reference for all 10 datasets used in the Bluestock Mutual Fund Analytics project.

It establishes a clear understanding of the available attributes, their business definitions, data types and database relationships.

This documentation supports the development of analytical SQL queries, exploratory data analysis, financial performance calculations and interactive dashboards.

By maintaining consistent data definitions and documenting data sources, the project establishes a reliable foundation for further analysis and reporting.

---

**Document:** Day 2 – Data Dictionary  
**Project:** Bluestock Mutual Fund Analytics Capstone  
**Technology Stack:** Python, Pandas, SQLite, SQLAlchemy and SQL  
**Status:** Completed
