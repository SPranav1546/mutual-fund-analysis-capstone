# B2 â€” Interactive Streamlit Application Validation Report

**Date:** 2026-12-31
**Component:** Bluestock Mutual Fund Analytics V2.0 â€” Bonus B2
**Launch Command:** `streamlit run app/Home.py` (from project root)

---

## 1. Files Created

- `app/Home.py` â€” Landing page with dynamic KPIs, read-only SQLite table inventory, navigation guide, latest ETL run status, and prominent 7-item mandatory data-quality panel.
- `app/pages/1_Industry_Overview.py` â€” 10-AMC sample AUM (`â‚¹62.74 L Cr`, explicitly NOT total Indian MF industry AUM), AUM reporting date & fund-house filters, year filter, SIP inflows & active accounts, folio growth (21 irregular observations), FY2025 category inflows, fund-house ranking table.
- `app/pages/2_Fund_Explorer.py` â€” Search by scheme name or AMFI code, filter by AMC / category / risk grade, AMFI audit badge (`MISMATCH` / `REVIEW` / `VERIFIED`), audit comparison expander, weekday-only NAV history chart, empty-state handling.
- `app/pages/3_Performance_Analytics.py` â€” Reuses validated `cagr_analysis.csv`, `sharpe_ratio.csv`, `sortino_ratio.csv`, `alpha_beta.csv`, `max_drawdown.csv`, `fund_scorecard.csv`; uses recomputed Sharpe (`Rf=6.5%`), excludes supplied Liquid-fund anomalies (`7.68`, `6.18`, `5.14`), discloses 5Y CAGR `NULL` & `RÂ² < 0.01`, CSV download.
- `app/pages/4_Risk_Analytics.py` â€” Historical 95% VaR/CVaR, rolling 90-observation Sharpe (`Rf=6.5%`, `min_periods=90`, zero-std guard), sector HHI (`0â€“10,000` scale, formatted `2,968.28`), risk-grade distribution, expandable metric definitions.
- `app/pages/5_Recommendations.py` â€” Reuses `recommender.recommend_funds` directly (zero duplicate algorithm), Low/Moderate/High risk selector, live parity check vs `reports/fund_recommendations.csv`, educational disclaimer, CSV download.
- `app/utils/database.py`, `app/utils/data_loader.py`, `app/utils/charts.py`, `app/utils/validation.py` â€” Read-only SQLite URI access, `@st.cache_data` loaders with manual cache refresh button (never runs ETL on page load), Bluestock-themed Plotly charts, shared theme CSS & warning helpers.

---

## 2. Defect Found & Fixed During Testing

- **Initial AppTest catch:** `app/utils/data_loader.py` queried `date` instead of schema column names `aum_date` (`fact_aum`) and `nav_date` (`fact_nav`), and passed `int(code_str)` instead of `TEXT` for `fact_nav.amfi_code`. Fixed to alias `aum_date AS date`, `nav_date AS date`, and bind `amfi_code` as string per `sql/schema.sql`.
- **Streamlit 1.69.0 deprecation cleanup:** Upgraded all `use_container_width=True` calls in `app/` to `width="stretch"` so test runs emit zero deprecation warnings.

---

## 3. Test Results by Category

### A. Automated Tests (Executed & Passed)

| Test | Method | Result | Evidence |
|---|---|---|---|
| `Home.py` render & KPIs | `streamlit.testing.v1.AppTest` | PASS | `exceptions=0, errors=0, warnings=0, markdowns=20, dataframes=2`; verified `62.74`, `31,002`, `26.12`, `33 MISMATCH` |
| `1_Industry_Overview.py` | `AppTest` | PASS | `exceptions=0, errors=0, warnings=0, markdowns=8, dataframes=1`; verified 10-AMC sample & FY2025 disclosures |
| `2_Fund_Explorer.py` | `AppTest` + search tests | PASS | `exceptions=0, errors=0, warnings=0`; empty search (`ZZZ_NONEXISTENT_SCHEME_XYZ`) triggers warning cleanly; AMFI `148567` hit succeeds |
| `3_Performance_Analytics.py` | `AppTest` | PASS | `exceptions=0, errors=0, warnings=0, markdowns=9, dataframes=2`; verified `1.463` top Sharpe & `7.68` exclusion notice |
| `4_Risk_Analytics.py` | `AppTest` | PASS | `exceptions=0, errors=0, warnings=0, markdowns=9`; verified `2,968.28` HHI formatting & `2.69%` VaR |
| `5_Recommendations.py` | `AppTest` + Low/Mod/High radio | PASS | `exceptions=0, errors=0, warnings=0`; verified `9/9 AMFI codes and order identical` parity vs `reports/fund_recommendations.csv` |
| Live HTTP startup probe | `streamlit run app/Home.py --server.headless true --server.port 8511` | PASS | `/_stcore/health` returned `(200, 'ok')`; `/` returned `(200, 2943 bytes)`; process terminated cleanly |

### B. Manual Tests Required (Browser Environment)
- **Visual inspection & screenshot capture:** `playwright` and `selenium` are not installed in `.venv`, so automated headless browser screenshots could not be captured. Run `streamlit run app/Home.py` locally to visually inspect responsiveness, Plotly hover tooltips, sidebar navigation, and CSV download dialogs. No fabricated screenshots were added.

### C. Limitations Reflected in UI
- All 7 mandatory data-quality disclosures are displayed prominently on `Home.py` and reinforced contextually on Pages 1â€“5.
- All AMFI codes display cleanly as integer identifiers (never `119599.0`).
