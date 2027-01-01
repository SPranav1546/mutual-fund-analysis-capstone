# B1 â€” Automated Weekday ETL Validation Report

**Date:** 2026-12-31
**Component:** Bluestock Mutual Fund Analytics V2.0 â€” Bonus B1
**Files:** `scripts/etl_pipeline.py`, `scripts/etl_checks.py`, `scripts/setup_scheduler.ps1`, `scripts/remove_scheduler.ps1`, `config/holidays.csv`, `logs/etl_run_history.csv`

---

## 1. Implementation Summary

- **Unified Orchestrator:** `scripts/etl_pipeline.py` extended with holiday awareness, verified-AMFI gating, non-destructive quality checks (`--quality-check`), date override testing (`--date YYYY-MM-DD`), prerequisite dry checks (`--check-only`), and structured CSV run logging (`logs/etl_run_history.csv`).
- **Reusable Safety Helpers:** `scripts/etl_checks.py` implements `load_holidays`, `classify_execution_day`, `get_verified_amfi_codes`, `fetch_json_with_retry`, `validate_nav_records`, `run_quality_checks`, `append_run_history`, and `get_latest_successful_etl_run`.
- **Holiday Calendar:** `config/holidays.csv` created with 4 clearly labelled `ILLUSTRATIVE_SAMPLE` entries for 2026. Weekends (`WEEKEND`) are classified distinctly from configured exchange holidays (`HOLIDAY`).
- **Windows Task Scheduler Scripts:** `scripts/setup_scheduler.ps1` (Monâ€“Fri 20:00 IST, `.venv\Scripts\python.exe`, `IgnoreNew` overlap protection, restart 2Ã— / 15m, logs to `logs/scheduler_etl.log`) and `scripts/remove_scheduler.ps1` (`-DisableOnly` or unregister). **Not registered automatically.**
- **Zero hard-coded absolute paths or secrets.**

---

## 2. Test Results by Category

### A. Automated Tests (Executed & Passed)

| Test | Command / Check | Result | Exit / Evidence |
|---|---|---|---|
| Prerequisite check (`--check-only`) | `python scripts/etl_pipeline.py --check-only` | PASS | Exit `0`; 10 raw CSVs, 5 scripts, `sql/schema.sql`, `bluestock_mf.db (10.44 MB)` verified; 0 files modified |
| Holiday skip | `--date 2026-01-26 --fetch-live --skip-offline --skip-db --quality-check` | PASS | Exit `0`; classified `HOLIDAY` (Republic Day sample); live fetch skipped; quality check `10 files / 87,533 rows / db_integrity_ok=True / failures=0`; run logged (`1610d34f6650`, `SUCCESS_WITH_SKIPS`) |
| Weekend classification | `--date 2026-01-24 --fetch-live --skip-offline --skip-db` | PASS | Exit `0`; classified `WEEKEND` (Saturday, distinct from holiday); live fetch skipped; run logged (`37271fe0c98e`, `SUCCESS_WITH_SKIPS`) |
| Verified-AMFI gate on open weekday | `--date 2026-01-27 --fetch-live --skip-offline --skip-db --quality-check` | PASS | Exit `0`; classified `WEEKDAY_OPEN`; `0 VERIFIED` (`{'MISMATCH': 33, 'REVIEW': 7}`); live updates safely skipped; historical data preserved; run logged (`2dfa5ccc54d7`, `SUCCESS_WITH_SKIPS`) |
| Invalid `--date` handling | `etl_pipeline.main(["--date", "not-a-date"])` | PASS | Exit `2` |
| `validate_nav_records` unit test | Fund-house mismatch, bad date, `nav <= 0`, duplicate dedup | PASS | Mismatch rejected; 1 valid deduped row kept, 2 error flags returned |
| `fetch_json_with_retry` unit test | Mocked `requests.ConnectionError` | PASS | Retried 2Ã— with exponential backoff and raised clean `RuntimeError` |
| `get_latest_successful_etl_run` | Read `logs/etl_run_history.csv` | PASS | Returned `2dfa5ccc54d7` (`SUCCESS_WITH_SKIPS`) |
| PowerShell parser syntax check | `[System.Management.Automation.Language.Parser]::ParseFile(...)` | PASS | `scripts/setup_scheduler.ps1`: `0` errors; `scripts/remove_scheduler.ps1`: `0` errors |
| D1â€“D7 regression check | SHA-256 baseline + SQLite `PRAGMA integrity_check` | PASS | `31/31` protected files unchanged; `integrity_check=ok`, `0` FK errors, `10/10` SQL queries pass |

### B. Tests Requiring Scheduled Execution Window (Not Auto-Registered)
- Registering `Bluestock_MF_Weekday_ETL` via `.\scripts\setup_scheduler.ps1`, verifying `Get-ScheduledTaskInfo`, and observing an actual Mondayâ€“Friday 20:00 IST trigger run.

### C. Tests Blocked by Unresolved Data Limitations
- **Full 40-scheme automated live NAV ingestion:** Blocked because `data/processed/scheme_code_audit.csv` currently reports **`33 MISMATCH`, `7 REVIEW`, `0 VERIFIED`**. Isolated sample testing remains separate via `python live_nav_fetch.py` (`125497`, `119018`).
- **Authoritative holiday calendar:** `config/holidays.csv` contains 4 `ILLUSTRATIVE_SAMPLE` entries and must be replaced with an official NSE/BSE/AMFI calendar before production scheduling.

---

## 3. Manual Setup Commands

```powershell
# Register weekday 8:00 PM IST task (manual execution required)
.\scripts\setup_scheduler.ps1

# Inspect registered task
Get-ScheduledTask -TaskName "Bluestock_MF_Weekday_ETL" | Get-ScheduledTaskInfo

# Disable or remove
.\scripts\remove_scheduler.ps1 -DisableOnly
.\scripts\remove_scheduler.ps1
```
