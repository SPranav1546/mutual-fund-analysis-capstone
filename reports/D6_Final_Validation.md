# D6 — Advanced Analytics Final Validation Report

**Validation Date:** 2026-12-30  
**Notebook:** `notebooks/Advanced_Analytics.ipynb`  
**Standalone Recommender:** `recommender.py`  
**Status:** **PASS** (0 execution errors, 0 unexecuted cells, consistent validated Sharpe methodology across D4, D6, and `recommender.py`)

---

## 1. Corrections Applied

1. **Rolling 90-Day Sharpe Ratio (`notebooks/Advanced_Analytics.ipynb`, Cells 4–5):**
   - Added explanatory Markdown documenting the exact excess-return formula and risk-free rate assumptions.
   - Replaced the previous `Rf = 0` approximation with the exact D4 methodology:
     - Annual risk-free rate: `Rf = 6.50%` p.a. (`0.065`)
     - Compounded daily risk-free rate: `Rf_daily = (1 + 0.065)^(1/252) - 1 ≈ 0.024993%`
     - `rolling_sharpe = (mean(r_daily - Rf_daily, 90) / std(r_daily, 90, ddof=1)) * sqrt(252)`
   - Explicitly guards against insufficient observations (`min_periods=90`) and zero standard deviation (`rolling_std > 0`, else `NaN`).
   - Regenerated `reports/rolling_sharpe_chart.png` clearly labelled *(Rf = 6.5% p.a., Exploratory)*.
2. **Recommender Integration (`notebooks/Advanced_Analytics.ipynb`, Cell 7):**
   - Removed the embedded code that previously overwrote `recommender.py` with the old version reading `clean_scheme_performance.csv`.
   - Removed the blocking `input()` call so the notebook executes cleanly end-to-end.
   - Imports `recommend_funds` and `print_warnings` directly from the validated standalone `recommender.py` (`data/processed/sharpe_ratio.csv`).
   - Regenerated `reports/fund_recommendations.csv` across all 3 risk profiles (`Low`, `Moderate`, `High`, top 3 each = `9` rows) with `supplied_sharpe_ratio`, `supplied_sharpe_flag`, and `amfi_audit_status` audit columns.
3. **Five Advanced Analytical Insights (`notebooks/Advanced_Analytics.ipynb`, Cells 9–10):**
   - Removed the unsupported use of supplied Liquid-fund Sharpe `7.68` as a validated result.
   - Replaced Insight 4 with the recomputed validated Sharpe result from `data/processed/sharpe_ratio.csv`: **`1.463`** for AMFI `148567` *(provisional name: Mirae Asset Large Cap Fund - Regular - Growth)*.
   - Retained `7.68` / `6.18` / `5.14` solely inside the `audit_caveat` field explaining they equal `return_3yr_pct` and are flagged `SUSPICIOUS_EQUALS_3Y_RETURN`.
   - Added explicit `audit_caveat` column to `reports/advanced_analytics_insights.csv`.

---

## 2. Commands Executed & Validation Results

| Step | Command | Result |
|---|---|---|
| Notebook execution | `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks/Advanced_Analytics.ipynb` | **Exit 0** — wrote `680,404` bytes; `11` total cells (`8` code, `3` markdown), `0` unexecuted, `0` errors, `2` embedded PNG charts |
| Output & consistency validation | `.\.venv\Scripts\python.exe scratch/validate_d6.py` | **Exit 0** — all 7 CSVs validated, `recommender.py == fund_recommendations.csv` passed for `Low`, `Moderate`, and `High` |

### Rolling 90-Day Excess-Return Sharpe Summary (`Rf = 6.50% p.a.`)

| AMFI Code | Valid Obs | Min Sharpe | Mean Sharpe | Max Sharpe |
| --- | ---: | ---: | ---: | ---: |
| `101207` | 1,060 | -2.997 | 0.172 | 4.387 |
| `118634` | 1,060 | -2.926 | 0.422 | 5.462 |
| `119095` | 1,060 | -4.132 | 0.088 | 4.665 |
| `119598` | 1,060 | -2.825 | 0.757 | 4.940 |
| `119599` | 1,060 | -5.059 | -0.123 | 4.276 |

### Regenerated Output Shapes

| Output File | Shape | Key Verified Result |
| --- | --- | --- |
| `reports/var_cvar_report.csv` | `(40, 6)` | Highest 95% daily VaR loss: `2.69%` (CVaR `3.24%`) for AMFI `119599` |
| `reports/investor_cohort_report.csv` | `(2, 7)` | `2024`: `4,803` investors, ₹225.81 Cr; `2025` (Jan–May): `197` investors, ₹1.90 Cr |
| `reports/sip_continuity_report.csv` | `(1362, 7)` | Investors with 6+ SIP transactions |
| `reports/sip_continuity_summary.csv` | `(6, 2)` | `28 / 1,362` regular (`2.06%`); `1,334` at-risk (`97.94%`) — simulated timing |
| `reports/sector_hhi_report.csv` | `(34, 7)` | Highest HHI: `2,968.28` (AMFI `119092`); avg across 34 Equity codes: `2,029.28` |
| `reports/fund_recommendations.csv` | `(9, 12)` | Top 3 per profile (`Low`, `Moderate`, `High`) using validated Sharpe (`0.904`, `1.463`, `1.319` leaders) |
| `reports/advanced_analytics_insights.csv` | `(5, 5)` | 5 verified insights with explicit `audit_caveat` column (no unvalidated `7.68`) |
| `reports/rolling_sharpe_chart.png` | PNG | Regenerated with `Rf = 6.5% p.a.` excess-return methodology |
| `reports/sector_hhi_concentration.png` | PNG | Regenerated cleanly (single snapshot `2025-12-31`) |

---

## 3. Remaining Warnings & Limitations

1. **AMFI Mapping Audit Unresolved:** `33 MISMATCH`, `7 REVIEW`, `0 VERIFIED` — all scheme names and fund-specific outputs remain provisional.
2. **Weekday-Only NAV History:** `9,200` rows per weekday Mon–Fri (`0` exchange holidays skipped) — rolling Sharpe, VaR, and CVaR are exploratory.
3. **Simulated Transactions:** `2024`/`2025` cohorts and `2.06%` SIP continuity rate reflect synthetic transaction timing, not real Indian investor attrition.
4. **Single Holdings Snapshot:** Sector HHI reflects `2025-12-31` only and assumes unverified AMFI-to-holdings links.
5. **Minor Warning / Note:** `nbformat` emitted a benign `MissingIDFieldWarning` on legacy cells; Insight 1 printed `119599.0` (float formatting from pandas row dtype) representing AMFI code `119599`.
6. **Educational Disclaimer:** Recommender outputs are strictly educational demonstrations, not personalised investment advice.
