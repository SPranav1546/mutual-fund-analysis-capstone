# Bluestock Fintech — Mutual Fund Analytics Capstone Project

An end-to-end **mutual fund analytics platform** built with **Python, SQLite, Jupyter Notebooks, and Power BI Desktop** covering ETL ingestion and validation, star-schema warehousing, exploratory data analysis, risk-adjusted performance metrics, advanced risk/investor analytics, and an interactive five-page Power BI dashboard.

> **Important Scope & Authenticity Notice:** This repository analyses a supplied sample of **40 schemes across 10 AMCs** — it does **not** represent all Indian mutual fund schemes or verified live fund-specific performance. All 40 scheme codes remain pending external MFAPI verification (**33 `MISMATCH`**, **7 `REVIEW`**, **0 `VERIFIED`**). Investor transaction records (`32,778` rows) are **synthetically simulated**. See [Data-Quality Limitations](#12-data-quality-limitations) before interpreting any fund-specific output.

---

## 1. Project Overview & Business Problem

Retail and wealth-analytics teams need a unified way to monitor Indian mutual fund industry growth, compare scheme risk-return profiles, inspect investor behaviour, and surface data-quality risks before making decisions.

**Objectives:**
1. Build a reproducible ETL pipeline ingesting and validating 10 mutual fund datasets into SQLite.
2. Design a normalised analytical star schema (`12` tables) with tested SQL queries.
3. Perform comprehensive EDA (`16` visualisations) across industry, scheme, and investor dimensions.
4. Compute and audit standard risk-adjusted performance metrics (CAGR, Sharpe, Sortino, Alpha, Beta, Maximum Drawdown, Tracking Error, Composite Scorecard).
5. Deliver advanced analytics (Historical VaR/CVaR, Rolling 90-day Sharpe, Investor Cohorts, SIP Continuity, Sector HHI, Educational Risk-Based Recommender).
6. Present insights in an interactive, audit-aware Power BI dashboard with native PDF/PNG exports.

---

## 2. Architecture & Technology Stack

```
Raw CSVs (10 files) + Optional mfapi.in live sample fetch
        │
        ▼
scripts/etl_pipeline.py  (logging, validation, error handling)
  ├── data_ingestion.py
  ├── amfi_code_validation.py
  ├── data_cleaning.py     → data/processed/clean_*.csv
  ├── database_loader.py   → bluestock_mf.db (local, gitignored)
  └── run_sql_queries.py   → sql/queries.sql (10/10 verified)
        │
        ├──▶ Performance Metrics (CAGR, Sharpe, Sortino, Alpha/Beta, Drawdown, Scorecard)
        ├──▶ Jupyter Notebooks (EDA, Performance Analytics, Advanced Analytics)
        ├──▶ Educational Recommender CLI (recommender.py)
        └──▶ Power BI Desktop Dashboard (dashboard/final/bluestock_mf_dashboard.pbix)
```

| Layer | Technologies |
|---|---|
| Data Processing | Python 3.11+, `pandas`, `numpy`, `scipy`, `requests` |
| Database | SQLite (`bluestock_mf.db`, local only), SQLAlchemy, `sql/schema.sql`, `sql/queries.sql` |
| Visualisation & Notebooks | `matplotlib`, `seaborn`, `plotly`, Jupyter (`nbconvert`, `nbformat`) |
| BI Dashboard | Microsoft Power BI Desktop (64 DAX measures, star schema, custom theme) |

---

## 3. Repository Structure

Existing root scripts are preserved in place to maintain relative path compatibility.

```text
├── data/
│   ├── raw/                             # 10 original supplied CSVs + live sample NAV extracts
│   └── processed/                       # 10 cleaned CSVs + performance metric CSVs
├── notebooks/
│   ├── EDA_Analysis.ipynb               # 16 EDA visualisations & 10 findings
│   ├── 04_performance_analytics.ipynb   # Validated CAGR, Sharpe, Sortino, Alpha/Beta, Scorecard
│   └── Advanced_Analytics.ipynb         # VaR/CVaR, Rolling Sharpe, Cohorts, SIP Continuity, HHI
├── scripts/
│   └── etl_pipeline.py                  # Unified ETL orchestrator with logging & CLI flags
├── sql/
│   ├── schema.sql                       # Copy of database schema DDL
│   └── queries.sql                      # 10 analytical SQL queries
├── dashboard/
│   └── final/
│       ├── bluestock_mf_dashboard.pbix  # Final Power BI report (opens on Industry Overview)
│       ├── Dashboard.pdf                # Native Power BI PDF export (4 visible pages)
│       ├── Dashboard_Implementation_Notes.md
│       ├── Industry_Overview.png
│       ├── Fund_Performance.png
│       ├── Investor_Analytics.png
│       └── SIP_Market_Trends.png
├── reports/
│   ├── Project_Audit_Report.md          # Complete 7-deliverable audit report
│   ├── eda_charts/                      # 16 PNG charts + 3 interactive Plotly HTML exports
│   └── *.csv / *.png                    # Advanced analytics outputs & verification reports
├── schema.sql                           # Original schema DDL (preserved)
├── data_dictionary.md                   # Dataset & column documentation
├── etl/analytics root scripts (*.py)    # Modular ingestion, cleaning, SQL, metrics & recommender
├── requirements.txt
└── .gitignore                           # Excludes .venv, *.db, *.sqlite*, *.log, scratch_inspect/
```

---

## 4. Datasets & Coverage

| Dataset (`data/processed/`) | Rows | Coverage / Scope | Notes |
|---|---:|---|---|
| `clean_fund_master.csv` | 40 | 10 AMCs (34 Equity, 6 Debt) | Scheme identities unverified vs MFAPI |
| `clean_nav_history.csv` | 46,000 | `2022-01-03` – `2026-05-29` (~4.40 yrs) | Weekday-only pattern (no exchange holiday gaps) |
| `clean_aum_by_fund_house.csv` | 90 | 10 AMCs × 9 reporting dates (`2022-03` – `2025-12`) | Period-end snapshots (`₹62.74 L Cr` latest) |
| `clean_monthly_sip_inflows.csv` | 48 | `2022-01` – `2025-12` | Initial 12 YoY growth cells NULL (no prior year) |
| `clean_category_inflows.csv` | 144 | `2024-04` – `2025-03` (FY25, 12 months) | Limited 1-year window |
| `clean_industry_folio_count.csv` | 21 | `2022-01` – `2025-12` | Irregularly spaced; no interpolation |
| `clean_scheme_performance.csv` | 40 | Snapshot | Supplied Liquid-fund Sharpe values flagged suspicious |
| `clean_investor_transactions.csv` | 32,778 | `2024-01-01` – `2025-05-30` | **Synthetically simulated** (`5,000` investors) |
| `clean_portfolio_holdings.csv` | 322 | `2025-12-31` (34 Equity schemes) | Single snapshot; 6 Debt schemes have 0 equity rows |
| `clean_benchmark_indices.csv` | 8,050 | `2022-01-03` – `2026-05-29` | 7 indices (`NIFTY50`, `NIFTY100`, `NIFTY500`, `NIFTY_MIDCAP150`, `BSE_SMALLCAP`, `CRISIL_GILT`, `CRISIL_LIQUID`) |

---

## 5. ETL Workflow & Database Schema

`scripts/etl_pipeline.py` orchestrates the existing root scripts with `pathlib.Path`, file/console logging (`logs/etl_pipeline_YYYYMMDD.log`), error handling, step deduplication, and meaningful exit codes (`0` = success, `1` = core step failure, `2` = prerequisite error, `3` = optional live-fetch warning).

**SQLite Star Schema (`sql/schema.sql`, `12` tables — `bluestock_mf.db` is gitignored):**
- **Dimensions (3):** `dim_date` (`1,340`), `dim_fund` (`40`), `dim_fund_house` (`10`)
- **Facts (9):** `fact_nav` (`46,000`), `fact_transactions` (`32,778`), `fact_benchmark_indices` (`8,050`), `fact_portfolio_holdings` (`322`), `fact_category_inflows` (`144`), `fact_aum` (`90`), `fact_sip_industry` (`48`), `fact_performance` (`40`), `fact_industry_folios` (`21`)
- **Verification:** `PRAGMA integrity_check = ok`, `0` foreign-key violations, `10/10` analytical queries in `sql/queries.sql` pass.

---

## 6. Performance & Advanced Analytics Highlights

### Performance Analytics (`notebooks/04_performance_analytics.ipynb`)
- **Risk-free rate convention:** `6.50%` p.a., compounded daily $R_{f,\text{daily}} = (1 + 0.065)^{1/252} - 1 \approx 0.024993\%$, annualised over `252` weekday periods.
- **CAGR:** Real provisional `scheme_name` lookup fixed; `40/40` 1Y & 3Y CAGRs computed; **`cagr_5yr_pct` kept `NULL`** (~4.40-year NAV span < 5 years).
- **Sharpe Ratio:** Recomputed range **`-0.515` to `1.463`**. Supplied `clean_scheme_performance.csv` Sharpe values are preserved separately (`supplied_sharpe_ratio`) and flagged: 3 Liquid funds (`120507`, `120844`, `101208`) have suspicious `sharpe_ratio == return_3yr_pct` (`7.68`, `6.18`, `5.14`), and 3 other Debt schemes show large gaps vs recomputed Sharpe.
- **Sortino Ratio:** Textbook LPM2 downside deviation relative to daily `MAR = Rf_daily` (retains negative-only sample std separately for audit comparison).
- **Alpha & Beta (Exploratory):** Excess-return CAPM using covariance/variance beta (matches OLS slope to `< 1e-16`) and category-matched benchmarks (`37 DIRECT`, `3 PROXY`). **40/40 schemes trigger `LOW_R2_EXPLORATORY`** (`R² ≤ 0.003`), so Alpha is excluded from the composite scorecard.
- **Composite Scorecard:** Rescaled weights (Alpha excluded) — 3Y CAGR `37.50%`, Sharpe `31.25%`, Expense Ratio `18.75%`, Max Drawdown `12.50%`.

### Advanced Analytics (`notebooks/Advanced_Analytics.ipynb` & `recommender.py`)
- **Historical VaR / CVaR (95%):** Highest 95% daily VaR loss is `2.69%` (CVaR `3.24%`) for AMFI `119599`.
- **Rolling 90-Day Sharpe:** Computed with `Rf = 6.50%` p.a. compounded daily, `min_periods=90`, and zero-variance protection.
- **Investor Cohorts (Simulated):** `2024` cohort (`4,803` investors) vs `2025` cohort (`197` investors).
- **SIP Continuity (Simulated):** `2.06%` regular (`28 / 1,362` investors with 6+ SIPs) — reflects simulated transaction spacing.
- **Sector HHI (`34` Equity funds):** Highest sector concentration is `2,968.28` (`119092`, single snapshot `2025-12-31`).
- **Educational Recommender CLI (`recommender.py`):** Non-blocking CLI using **validated recomputed Sharpe ratio**, AMFI warnings, and educational-only disclaimer.

---

## 7. Power BI Dashboard Pages

Built in Power BI Desktop (`dashboard/final/bluestock_mf_dashboard.pbix`, `64` DAX measures, `13` active relationships). Full details in [`dashboard/final/Dashboard_Implementation_Notes.md`](dashboard/final/Dashboard_Implementation_Notes.md).

### Industry Overview
Latest AUM across 10 AMCs (`₹62.74 L Cr`), SIP inflows (`₹31,002 Cr`), total folios (`26.12 Cr`), 9-point AUM trend, AMC market share, and category folio trends.

![Industry Overview](dashboard/final/Industry_Overview.png)

### Fund Performance
40-bubble Risk vs Return scatter plot (1 bubble per AMFI code), indexed NAV vs Benchmark comparison, and sortable scorecard with right-click drill-through to `Fund NAV Detail`.

![Fund Performance](dashboard/final/Fund_Performance.png)

### Investor Analytics *(Simulated Data)*
State, age group, city tier (`T30` vs `B30`), gender, transaction-type mix (`32,778` synthetic rows, `5,000` investors, `₹352.16 Cr`).

![Investor Analytics](dashboard/final/Investor_Analytics.png)

### SIP & Market Trends
Dual-axis SIP inflows vs Nifty 50 (`Jan 2022`–`Dec 2025`), SIP AUM & active accounts (`9.35 Cr`, `₹15.90 L Cr`), chronological FY25 category inflow heatmap (`Apr 24`–`Mar 25`), and Top 5 FY25 categories in full `₹ Crore`.

![SIP & Market Trends](dashboard/final/SIP_Market_Trends.png)

### Fund NAV Detail *(Hidden Drill-Through Page)*
Accessed via right-clicking any AMFI code in the `Fund Performance` scorecard. Displays AMFI code as primary identity, dynamic amber provisional/mismatch warning banners, exploratory NAV & benchmark charts, and a validation gate suppressing unvalidated equity holdings (`0` rows displayed until `AMFI Audit Status = "VERIFIED"`).

---

## 8. Verified Key Findings

- **Industry AUM (10 AMCs):** Grew from `₹30.18 L Cr` (Mar 2022) to `₹62.74 L Cr` (Dec 2025).
- **Monthly SIP Inflows:** Reached `₹31,002 Cr` in Dec 2025 with `9.35 Cr` active accounts and `₹15.90 L Cr` SIP AUM.
- **Total Industry Folios:** Doubled from `13.26 Cr` (Jan 2022) to `26.12 Cr` (Dec 2025).
- **FY25 Category Net Inflows (`Apr 2024`–`Mar 2025`):** Total `₹9,32,239 Cr`, led by Liquid (`₹4,51,275 Cr`), Sectoral/Thematic (`₹1,03,829 Cr`), Flexi Cap (`₹63,989 Cr`), Large & Mid Cap (`₹57,752 Cr`), and Short Duration (`₹55,530 Cr`).
- **Simulated Investor Profile:** `60.15%` SIP transactions (`19,716`), average SIP `₹11,018`, T30 share `₹231.93 Cr` vs B30 `₹120.23 Cr`.

---

## 9. Installation & Setup

```bash
git clone https://github.com/SPranav1546/mutual-fund-analysis-capstone.git
cd mutual-fund-analysis-capstone
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 10. Running the Project

### ETL Pipeline
```bash
# Validate prerequisites only (no files modified)
python scripts/etl_pipeline.py --check-only

# Run ingestion, AMFI validation, and cleaning (skip SQLite reload)
python scripts/etl_pipeline.py --skip-db

# Full offline rebuild (ETL + SQLite load + SQL verification + performance metrics)
python scripts/etl_pipeline.py --include-metrics

# Include optional live sample fetch from mfapi.in (codes 125497 & 119018 only)
python scripts/etl_pipeline.py --fetch-live --include-metrics
```

### Educational Fund Recommender CLI
```bash
python recommender.py --risk Low --top-n 3
python recommender.py --risk Moderate --top-n 3
python recommender.py --risk High --top-n 5
```

### Accessing the Power BI Dashboard
- Open `dashboard/final/bluestock_mf_dashboard.pbix` in **Microsoft Power BI Desktop** (opens on `Industry Overview`).
- Right-click any `amfi_code` row on `Fund Performance` → **Drill through → Fund NAV Detail**.
- View the static 4-page export in `dashboard/final/Dashboard.pdf` (hidden drill-through page omitted by Power BI's default PDF export).

---

## 11. Data-Quality Limitations

1. **AMFI Scheme-Code Audit Pending:** External checks flagged **33 `MISMATCH`**, **7 `REVIEW`**, and **0 `VERIFIED`** codes (e.g., `125497` maps to *HDFC Top 100 Direct* in supplied `FundMaster` vs *SBI Small Cap Direct* on `mfapi.in`). Mappings were **not** silently altered.
2. **Weekday-Only NAV History:** `clean_nav_history.csv` has exactly `9,200` rows per weekday Mon–Fri (`0` market holidays skipped) — **not** verified holiday-adjusted exchange trading days.
3. **Near-Zero NAV–Benchmark Correlation:** `beta ∈ [-0.067, 0.103]`, `R² ≤ 0.003` across all 40 schemes; Alpha, Beta, and Tracking Error (`18.73%–23.25%`) are strictly exploratory.
4. **Supplied Liquid-Fund Sharpe Anomaly:** `clean_scheme_performance.csv` lists `sharpe_ratio == return_3yr_pct` (`7.68`, `6.18`, `5.14`) for 3 Liquid funds. Recomputed Sharpe values (`max = 1.463`) are used in `recommender.py` and `fund_scorecard.py`.
5. **Simulated Transactions:** All `32,778` rows in `clean_investor_transactions.csv` are synthetic; investor behaviour and `2.06%` SIP continuity metrics are illustrative only.
6. **Limited Historical Windows:** Holdings = single snapshot (`2025-12-31`); Category inflows = FY25 only (`Apr 2024`–`Mar 2025`); 5-year CAGR = unavailable (`~4.40` yr NAV span).
7. **Not Financial Advice:** Recommender outputs and rankings are strictly for educational/analytical demonstration.

---

## 12. Version 2.0 Bonus Features (B1, B2, B5)

Version 2.0 extends the completed D1–D7 capstone without altering raw/cleaned datasets, SQLite schema, analytical formulas, Power BI dashboard, or final report/presentation.

### B1 — Automated Weekday ETL Pipeline
- **Orchestrator:** `scripts/etl_pipeline.py` + `scripts/etl_checks.py` (holiday awareness, verified-AMFI gating, retry/backoff, non-destructive quality checks, execution history at `logs/etl_run_history.csv`).
- **Holiday calendar:** `config/holidays.csv` (contains clearly labelled `ILLUSTRATIVE_SAMPLE` entries — maintain with an official NSE/BSE/AMFI exchange calendar). Weekends are classified separately from holidays.
- **AMFI live-fetch safety gate:** Automatic fund-specific live NAV updates run **only** for codes marked `VERIFIED` in `data/processed/scheme_code_audit.csv`. With `0 VERIFIED` mappings (`33 MISMATCH`, `7 REVIEW`), live scheme-level ingestion is safely skipped and logged.
- **Windows Task Scheduler (Mon–Fri 8:00 PM IST, manual registration required):**
  ```powershell
  .\scripts\setup_scheduler.ps1          # Register task (add -IncludeMetrics if desired)
  .\scripts\remove_scheduler.ps1         # Unregister task (or -DisableOnly)
  ```

### B2 — Interactive Streamlit Application (`app/`)
Launch from the project root:
```bash
streamlit run app/Home.py
```
Pages reuse the read-only SQLite database (`bluestock_mf.db`), `data/processed/*.csv`, `reports/*.csv`, and `recommender.py` directly (zero duplicate algorithms, never triggers ETL on page load):
- `app/Home.py` — Dynamic KPIs, database snapshot, navigation guide, mandatory 7-item data-quality panel, latest ETL run status.
- `app/pages/1_Industry_Overview.py` — 10-AMC sample AUM (`₹62.74 L Cr`), SIP trend, folio growth, FY2025 category inflows.
- `app/pages/2_Fund_Explorer.py` — Search by name/AMFI, AMC/category/risk filters, AMFI audit badges, NAV history.
- `app/pages/3_Performance_Analytics.py` — Validated CAGR, Sharpe (`Rf=6.5%`), Sortino, exploratory Alpha/Beta, scorecard & CSV export.
- `app/pages/4_Risk_Analytics.py` — Historical 95% VaR/CVaR, rolling 90-obs Sharpe, sector HHI (`0–10,000` scale).
- `app/pages/5_Recommendations.py` — Direct `recommender.py` integration with parity check against `reports/fund_recommendations.csv`.

#### Streamlit V2.0 Redesign Screenshots (Verified via Chrome CDP)
| Home — Mutual Fund Intelligence | Industry Overview |
|---|---|
| ![Streamlit Home](reports/streamlit_redesign/01_Home.png) | ![Streamlit Industry Overview](reports/streamlit_redesign/02_Industry_Overview.png) |

| Fund Explorer | Risk Analytics & Concentration |
|---|---|
| ![Streamlit Fund Explorer](reports/streamlit_redesign/03_Fund_Explorer.png) | ![Streamlit Risk Analytics](reports/streamlit_redesign/05_Risk_Analytics.png) |

| Performance Analytics | Fund Recommendations |
|---|---|
| ![Streamlit Performance Analytics](reports/streamlit_redesign/04_Performance_Analytics.png) | ![Streamlit Recommendations](reports/streamlit_redesign/06_Recommendations.png) |

### B5 — Automated Weekly HTML Email Report
- **Files:** `scripts/weekly_report.py`, `reports/templates/weekly_email.html`, `.env.example`, outputs saved under `reports/weekly/`.
- **SMTP setup:** Copy `.env.example` to `.env` (gitignored) and configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_USE_TLS`, `EMAIL_SENDER`, and `EMAIL_RECIPIENTS`.
- **Dry-run (safe, no email sent):**
  ```bash
  python scripts/weekly_report.py --dry-run
  ```
- **Send (fails safely with exit code 2 if SMTP env vars are missing):**
  ```bash
  python scripts/weekly_report.py --send
  ```
- **Weekly Task Scheduler (Monday 8:30 AM IST, manual registration required):**
  ```powershell
  .\scripts\setup_weekly_report_scheduler.ps1
  .\scripts\remove_weekly_report_scheduler.ps1
  ```
- Report checks `logs/etl_run_history.csv` and flags `STALE`, `NO HISTORY`, or `LAST RUN FAILED — FALLBACK` directly in the email header banner.

### Troubleshooting
- **Streamlit asks for email on first launch:** Leave blank and press Enter, or run with `--server.headless true`.
- **Weekly report aborts with exit code 2:** Configure `.env` from `.env.example` before running `--send`.
- **Scheduled task does not fire at IST:** Confirm Windows host timezone is set to India Standard Time (`UTC+05:30`).

---

## 13. Future Enhancements

- Complete manual upstream verification of all 40 AMFI scheme-code mappings to unlock live fund-specific ingestion and validated holdings.
- Replace `ILLUSTRATIVE_SAMPLE` entries in `config/holidays.csv` with an authoritative NSE/BSE/AMFI exchange holiday calendar.
- Capture and embed live browser screenshots of the Streamlit application once viewed in a browser environment.
- Re-run Markowitz Efficient Frontier and Monte Carlo projections once verified live NAV series replace supplied data (Bonus B3/B4).
- Configure live SMTP credentials locally for scheduled Monday 8:30 AM IST email delivery.
