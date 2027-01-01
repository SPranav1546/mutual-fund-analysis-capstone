# Bluestock Fintech Mutual Fund Analytics Capstone — Project Audit Report (Updated Post-Polish)

**Original Audit Date:** 2026-12-30 (Phase 1 baseline)  
**Updated Status Date:** 2026-12-30 (Post-D1/D4/D6/D7 completion & final polish)  
**Repository:** `https://github.com/SPranav1546/mutual-fund-analysis-capstone.git`  
**Branch:** `main` (HEAD at commit `4051cc7`; all new/modified files remain **unstaged** pending user review)

---

## 1. Executive Summary

All **seven core capstone deliverables (D1–D7)** are now substantially complete or complete and verified against live executions, cleaned CSVs, SQLite integrity checks, Power BI Desktop rendering, and native Microsoft Office PDF exports:

- **Completed:** **D2** (SQLite DB & Schema), **D3** (EDA Notebook), **D4** (Performance Metrics & Notebook), **D5** (Power BI Dashboard), **D6** (Advanced Analytics & Recommender), **D7** (Final Report & Presentation).
- **Substantially Complete / Partial:** **D1** (ETL orchestrator `scripts/etl_pipeline.py` implemented and tested end-to-end; automated weekday 8 PM scheduler and full 40-scheme live API fetch remain future enhancements).
- **Unresolved Data Limitations (preserved intentionally):** AMFI mapping audit (`33 MISMATCH`, `7 REVIEW`, `0 VERIFIED`), weekday-only NAV series (no exchange holiday gaps), near-zero NAV–benchmark `R² < 0.01`, suspicious supplied Liquid-fund Sharpe ratios (`7.68`, `6.18`, `5.14`), synthetic investor transactions (`32,778` rows), single-snapshot holdings (`2025-12-31`), FY2025-only category inflows, and unavailable 5-year CAGR (`NULL`).

---

## 2. Deliverable Completion Table (Current Repository State)

| ID | Deliverable | Weight | Status | Verified Evidence |
| --- | --- | ---: | --- | --- |
| **D1** | ETL pipeline script | 15% | **Substantially Complete** | `scripts/etl_pipeline.py` (`pathlib.Path`, `logging`, exit codes `0/1/2/3`, `--check-only` & `--skip-db` 3/3 passed in `3.50s`); live fetch covers 2 sample codes (`125497`, `119018`) |
| **D2** | SQLite database & schema | 10% | **Complete** | `bluestock_mf.db` (`PRAGMA integrity_check = ok`, `0` FK violations, `12` tables), `sql/schema.sql` (SHA-256 identical to root `schema.sql`), `sql/queries.sql` (`10/10` pass), DB gitignored |
| **D3** | EDA notebook | 15% | **Complete** | `notebooks/EDA_Analysis.ipynb` (`0` unexecuted, `0` errors), **16 exported charts** + 3 interactive HTML exports, 10 documented findings + caveats |
| **D4** | Performance metrics & notebook | 15% | **Complete** | `notebooks/04_performance_analytics.ipynb` (`13` cells, `0` errors, `5` embedded PNGs), corrected `cagr_analysis.py` (real names, 5Y `NULL`), `sharpe_ratio.py` (`Rf=6.5%` compounded daily, range `-0.515..1.463`, flags 6 Debt anomalies), `sortino_ratio.py` (LPM2), `alpha_beta_analysis.py` (excess-return CAPM, `40/40 LOW_R2_EXPLORATORY`), `fund_scorecard.py` |
| **D5** | Power BI dashboard | 20% | **Complete** | `dashboard/final/bluestock_mf_dashboard.pbix` (opens on `Industry Overview`, `64` DAX measures, `13` active relationships), live-verified slicers/scatter/sorting/drill-through, `Dashboard.pdf` (4 visible pages), 4 fresh PNGs, AMFI warnings & holdings gate active |
| **D6** | Advanced analytics & recommender | 10% | **Complete** | `notebooks/Advanced_Analytics.ipynb` (`11` cells, `0` errors, rolling 90-day Sharpe corrected to `Rf=6.5%`), non-blocking CLI `recommender.py` (validated Sharpe + warnings), `reports/advanced_analytics_insights.csv` (recomputed `1.463`, supplied `7.68` audit-only), `reports/D6_Final_Validation.md` |
| **D7** | Final report & presentation | 15% | **Complete** | `reports/Final_Report.docx` & `Final_Report.pdf` (`18` clean pages, native Word PDF export), `reports/Presentation.pptx` & `Presentation.pdf` (`12` slides, native PowerPoint PDF export), `reports/D7_Final_Validation.md`, `reports/Final_Submission_QA.md` |

---

## 3. Repository & GitHub Readiness Status

- **Updated files:** `.gitignore` now excludes `*.db`, `*.sqlite`, `*.sqlite3`, `*.log`, `*.tmp`, `*.bak`, `~*.pbix`, `scratch_inspect/`, `.venv/`, `venv/`, `__pycache__/`, `*.pyc`, `.ipynb_checkpoints/`, `.env`, `.DS_Store`.
- **Documentation added:** `README.md` (with relative screenshot links to `dashboard/final/*.png`), `reports/D6_Final_Validation.md`, `reports/D7_Final_Validation.md`, `reports/Final_Submission_QA.md`.
- **Database safety:** `bluestock_mf.db` (`10.44 MB`) is **NOT tracked** and has never been committed to Git history.
- **AMFI audit files preserved untracked:** `data/processed/scheme_code_audit.csv`, `scheme_mapping_candidates.csv`, `scheme_mapping_review.csv`.
- **Git action status:** `0` files staged; no `git add`, `git commit`, `git push`, or `git reset` executed.

---

## 4. Clearly Separated Categories

### A. Completed Deliverables
- D2 SQLite Star Schema (`bluestock_mf.db` local, `sql/schema.sql`, `sql/queries.sql` 10/10 pass)
- D3 EDA (`notebooks/EDA_Analysis.ipynb`, 16 charts, 10 findings)
- D4 Performance Metrics (`notebooks/04_performance_analytics.ipynb`, corrected CSVs & formulas)
- D5 Power BI Dashboard (`dashboard/final/`, verified live interactions, native PDF & 4 PNGs)
- D6 Advanced Analytics (`notebooks/Advanced_Analytics.ipynb`, CLI `recommender.py`, validated `D6_Final_Validation.md`)
- D7 Final Report & Presentation (`Final_Report.docx/.pdf`, `Presentation.pptx/.pdf`, `Final_Submission_QA.md`)
- Git Hygiene & Documentation (`.gitignore`, `README.md`)

### B. Partially Completed Items
- **D1 live ingestion scope:** `scripts/etl_pipeline.py` orchestrates the offline ETL & SQLite load end-to-end; `live_nav_fetch.py` currently checks 2 sample codes (`125497`, `119018`) rather than all 40 schemes.
- **Root-vs-subfolder layout:** Root `.py` scripts and `schema.sql` were intentionally kept in place (with `sql/schema.sql` mirrored) to avoid breaking existing relative paths.

### C. Remaining Data-Quality Limitations (Unresolved Upstream)
1. AMFI scheme-code mapping audit: **33 `MISMATCH`, 7 `REVIEW`, 0 `VERIFIED`**.
2. Weekday-only NAV history (`9,200` rows per weekday Mon–Fri; `0` exchange holiday gaps).
3. Near-zero NAV-to-benchmark correlations (`R² < 0.01`, `β ∈ [-0.067, 0.103]`).
4. Supplied suspicious Liquid-fund Sharpe values (`7.68`, `6.18`, `5.14` equal `return_3yr_pct`) — preserved upstream, excluded from validated rankings.
5. Simulated investor transactions (`32,778` rows, `5,000` investors; `2.06%` SIP continuity is illustrative).
6. Single portfolio holdings snapshot (`2025-12-31`, 34 Equity schemes).
7. FY2025-only category inflows (`Apr 2024`–`Mar 2025`).
8. Unavailable 5-year CAGR (`NULL`, ~4.40-year NAV history).
9. Irregularly spaced folio counts (`21` observations, `2022–2025`).
10. Sample AUM (`₹62.74 L Cr` across 10 AMCs) ≠ total Indian mutual fund industry AUM.

### D. Future Enhancements (Optional Bonus Challenges)
- **B1:** Weekday 8 PM IST scheduled execution of `scripts/etl_pipeline.py --fetch-live` with holiday calendar & retry/backoff across all 40 verified AMFI codes.
- **B2:** Optional Streamlit web application reusing validated CSVs/SQLite and `recommender.py`.
- **B3:** 5-year Monte Carlo NAV projection (only once verified holiday-adjusted NAVs replace supplied series).
- **B4:** Markowitz Efficient Frontier optimisation (only once genuine cross-scheme correlations exist).
- **B5:** Automated weekly HTML summary email generator with dry-run output mode.
