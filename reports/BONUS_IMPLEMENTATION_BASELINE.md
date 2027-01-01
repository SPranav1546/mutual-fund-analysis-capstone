# Bluestock Mutual Fund Analytics — Bonus Implementation Baseline (V2.0)

**Baseline Date:** 2026-12-31  
**Scope:** Pre-implementation inventory prior to adding **B1** (Automated Weekday ETL), **B2** (Streamlit Web Application), and **B5** (Automated Weekly HTML Email Report).  
**Protection Snapshot:** SHA-256 baseline hashes captured for `31` protected D1–D7 files (all `data/processed/*.csv`, `bluestock_mf.db`, `sql/schema.sql`, `sql/queries.sql`, `dashboard/final/bluestock_mf_dashboard.pbix`, `reports/Final_Report.*`, `reports/Presentation.*`, `reports/fund_recommendations.csv`, `reports/advanced_analytics_insights.csv`).

---

## 1. Existing Files & Reusable Functionality

| Component | Existing Files | Reusable Entrypoints / Outputs |
|---|---|---|
| ETL Orchestrator | `scripts/etl_pipeline.py` | Orchestrates ingestion, AMFI validation, cleaning, SQLite load, SQL verification, and optional metrics (`--check-only`, `--skip-db`, `--include-metrics`, `--fetch-live`, `--verbose`, exit codes `0/1/2/3`) |
| Live NAV Sample Fetch | `live_nav_fetch.py` | Fetches sample codes `125497` and `119018` from `https://api.mfapi.in/mf` with metadata/null/positive/duplicate checks |
| Ingestion / Cleaning / DB | `data_ingestion.py`, `amfi_code_validation.py`, `data_cleaning.py`, `database_loader.py`, `run_sql_queries.py` | Preserved at repo root; all use `pathlib.Path(__file__).resolve().parent` |
| SQLite Warehouse | `bluestock_mf.db` (`10.44 MB`, gitignored), `schema.sql`, `sql/schema.sql`, `sql/queries.sql` | 12 tables (`3` dim, `9` fact), `PRAGMA integrity_check = ok`, `0` FK violations, `10/10` queries passing |
| Performance Metrics | `daily_returns.py`, `cagr_analysis.py`, `sharpe_ratio.py`, `sortino_ratio.py`, `alpha_beta_analysis.py`, `max_drawdown.py`, `fund_scorecard.py`, `benchmark_comparison.py` | Produces validated CSVs in `data/processed/` (`Rf = 6.50%` p.a., compounded daily `Rf_daily`, `252` weekday periods) |
| Recommender Engine | `recommender.py` | Reusable `recommend_funds(risk_appetite, top_n=3)` and `print_warnings()`, reading `sharpe_ratio.csv` + `clean_scheme_performance.csv` + `cagr_analysis.csv` + `max_drawdown.csv` + optional `scheme_code_audit.csv` |
| Notebooks | `notebooks/EDA_Analysis.ipynb`, `04_performance_analytics.ipynb`, `Advanced_Analytics.ipynb` | Executed cleanly (`0` errors) |
| Power BI Dashboard | `dashboard/final/bluestock_mf_dashboard.pbix`, `Dashboard.pdf`, 4 PNGs, `Dashboard_Implementation_Notes.md` | **Protected — do not modify** |
| Final Report & Deck | `reports/Final_Report.docx/.pdf` (`18` pp), `reports/Presentation.pptx/.pdf` (`12` slides) | **Protected — do not modify** |
| AMFI Audit Files | `data/processed/scheme_code_audit.csv`, `scheme_mapping_candidates.csv`, `scheme_mapping_review.csv` | **Protected — untracked, do not modify or remove** |

---

## 2. Database Tables (`bluestock_mf.db`)

- **Dimensions (3):** `dim_date` (`1,340`), `dim_fund` (`40`), `dim_fund_house` (`10`)
- **Facts (9):** `fact_nav` (`46,000`), `fact_transactions` (`32,778`), `fact_benchmark_indices` (`8,050`), `fact_portfolio_holdings` (`322`), `fact_category_inflows` (`144`), `fact_aum` (`90`), `fact_sip_industry` (`48`), `fact_performance` (`40`), `fact_industry_folios` (`21`)

---

## 3. Data Sources & Known Limitations (Preserved Across V2.0)

1. **AMFI Scheme-Code Audit:** **`33 MISMATCH`, `7 REVIEW`, `0 VERIFIED`** — automatic fund-specific live NAV updates are **blocked** until mappings are verified upstream.
2. **Weekday-Only NAV History:** `clean_nav_history.csv` has `9,200` rows per weekday Mon–Fri (`0` exchange holiday gaps); annualised figures are exploratory.
3. **Near-Zero Benchmark `R²`:** `R² < 0.01` (`max = 0.0028`) and `β ∈ [-0.067, 0.103]` across all 40 schemes.
4. **Supplied Liquid-Fund Sharpe Anomaly:** `clean_scheme_performance.csv` lists `sharpe_ratio == return_3yr_pct` (`7.68`, `6.18`, `5.14`); recomputed values in `sharpe_ratio.csv` (`max = 1.463`) are used everywhere in V2.0.
5. **Simulated Investor Transactions:** `32,778` synthetic rows (`5,000` investors, Jan 2024–May 2025); `2.06%` SIP continuity is illustrative only.
6. **Single Holdings Snapshot:** `322` rows dated `2025-12-31` across 34 Equity schemes (6 Debt schemes have 0 equity rows).
7. **Limited Historical Windows:** Category inflows = FY2025 only (`Apr 2024–Mar 2025`); 5-year CAGR = `NULL` (`~4.40`-yr NAV span); irregular folio spacing (`21` rows).
8. **10-AMC Sample Scope:** `₹62.74 L Cr` is the 10-AMC sample total, **not** total Indian mutual fund industry AUM.

---

## 4. Planned Additions (Non-Destructive)

- **B1:** `config/holidays.csv`, `scripts/etl_checks.py` (retry/backoff live verifier, holiday check, quality checks, run history logger), extended `scripts/etl_pipeline.py` (retaining all existing flags), `scripts/setup_scheduler.ps1`, `scripts/remove_scheduler.ps1`, `logs/etl_run_history.csv`, `reports/B1_ETL_VALIDATION.md`.
- **B2:** `app/Home.py`, `app/pages/1_Industry_Overview.py` .. `5_Recommendations.py`, `app/utils/{database,data_loader,charts,validation}.py`, screenshots, `reports/B2_STREAMLIT_VALIDATION.md`.
- **B5:** `.env.example`, `reports/templates/weekly_email.html`, `scripts/weekly_report.py`, `scripts/setup_weekly_report_scheduler.ps1`, `scripts/remove_weekly_report_scheduler.ps1`, `reports/weekly/` dry-run output, `reports/B5_EMAIL_VALIDATION.md`.
- **Docs & QA:** Updated `requirements.txt`, updated `README.md`, `reports/BONUS_FINAL_VALIDATION.md`.
