"""
Bluestock Fintech - Mutual Fund Analytics Capstone (V2.0 / B1)
Reusable ETL safety, holiday calendar, retry/backoff API verification,
data-quality validation, and execution history logging helpers.

Uses pathlib.Path exclusively; contains zero hard-coded absolute paths or secrets.
"""

from __future__ import annotations

import csv
import logging
import sqlite3
import time
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import requests

REQUIRED_CSV_COLUMNS: dict[str, list[str]] = {
    "clean_fund_master.csv": ["amfi_code", "fund_house", "scheme_name", "category", "sub_category", "plan"],
    "clean_nav_history.csv": ["amfi_code", "date", "nav"],
    "clean_aum_by_fund_house.csv": ["date", "fund_house", "aum_lakh_crore"],
    "clean_monthly_sip_inflows.csv": ["month", "sip_inflow_crore", "active_sip_accounts_crore"],
    "clean_category_inflows.csv": ["month", "category", "net_inflow_crore"],
    "clean_industry_folio_count.csv": ["month", "total_folios_crore"],
    "clean_scheme_performance.csv": ["amfi_code", "return_3yr_pct", "sharpe_ratio", "risk_grade"],
    "clean_investor_transactions.csv": ["investor_id", "transaction_date", "amount_inr", "transaction_type"],
    "clean_portfolio_holdings.csv": ["amfi_code", "stock_symbol", "sector", "weight_pct", "portfolio_date"],
    "clean_benchmark_indices.csv": ["date", "index_name", "close_value"],
}

RUN_HISTORY_COLUMNS = [
    "run_id",
    "start_timestamp",
    "end_timestamp",
    "status",
    "mode",
    "records_processed",
    "records_inserted_or_updated",
    "records_skipped",
    "api_failures",
    "validation_failures",
    "error_message",
]

API_BASE_URL = "https://api.mfapi.in/mf"


def load_holidays(holidays_csv: Path) -> dict[str, str]:
    """Load configured exchange holidays from CSV (YYYY-MM-DD -> description)."""
    holidays: dict[str, str] = {}
    if not holidays_csv.exists():
        return holidays
    with holidays_csv.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_date = (row.get("date") or "").strip()
            if not raw_date:
                continue
            try:
                parsed = datetime.strptime(raw_date, "%Y-%m-%d").strftime("%Y-%m-%d")
                holidays[parsed] = (row.get("description") or "Configured holiday").strip()
            except ValueError:
                continue
    return holidays


def classify_execution_day(target_date: date, holidays_csv: Path) -> tuple[str, str]:
    """
    Distinguish weekends from configured exchange holidays.
    Returns (classification, reason):
      - ('WEEKEND', 'Saturday/Sunday - not an exchange holiday')
      - ('HOLIDAY', description)
      - ('WEEKDAY_OPEN', 'Regular weekday eligible for checks')
    """
    if target_date.weekday() >= 5:
        return "WEEKEND", f"{target_date.strftime('%A')} (weekend; not classified as an exchange holiday)"
    holidays = load_holidays(holidays_csv)
    key = target_date.strftime("%Y-%m-%d")
    if key in holidays:
        return "HOLIDAY", holidays[key]
    return "WEEKDAY_OPEN", "Scheduled weekday (no configured holiday match)"


def get_verified_amfi_codes(audit_csv: Path) -> tuple[list[dict[str, str]], dict[str, int]]:
    """
    Return ONLY schemes explicitly marked status == 'VERIFIED' in scheme_code_audit.csv.
    Never treats MISMATCH or REVIEW codes as verified.
    """
    if not audit_csv.exists():
        return [], {"MISSING_AUDIT_FILE": 1}
    df = pd.read_csv(audit_csv)
    if "status" not in df.columns or "amfi_code" not in df.columns:
        return [], {"INVALID_AUDIT_SCHEMA": 1}

    counts = df["status"].astype(str).str.strip().str.upper().value_counts().to_dict()
    verified_rows = df[df["status"].astype(str).str.strip().str.upper() == "VERIFIED"]
    verified = [
        {
            "amfi_code": str(r["amfi_code"]).strip(),
            "expected_scheme_name": str(r.get("expected_scheme_name", "")).strip(),
            "expected_fund_house": str(r.get("expected_fund_house", "")).strip(),
        }
        for _, r in verified_rows.iterrows()
    ]
    return verified, counts


def fetch_json_with_retry(
    url: str,
    timeout: int = 20,
    max_retries: int = 3,
    backoff_sec: float = 1.5,
    logger: logging.Logger | None = None,
) -> dict[str, Any]:
    """GET JSON with timeout and exponential retry/backoff."""
    headers = {"User-Agent": "Bluestock-MF-Analytics-ETL/2.0"}
    last_exc: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.get(url, headers=headers, timeout=timeout)
            resp.raise_for_status()
            payload = resp.json()
            if not isinstance(payload, dict) or payload.get("status") != "SUCCESS":
                raise ValueError(f"Unexpected API status payload for {url}")
            return payload
        except (requests.RequestException, ValueError) as exc:
            last_exc = exc
            if logger:
                logger.warning("API attempt %d/%d failed for %s: %s", attempt, max_retries, url, exc)
            if attempt < max_retries:
                time.sleep(backoff_sec * (2 ** (attempt - 1)))
    raise RuntimeError(f"API fetch failed after {max_retries} attempts: {last_exc}")


def validate_nav_records(
    records: list[dict[str, Any]],
    amfi_code: str,
    expected_fund_house: str,
    actual_meta: dict[str, Any],
) -> tuple[pd.DataFrame, list[str]]:
    """
    Validate live NAV payload BEFORE any write:
    - Fund-house identity match
    - Valid parseable dates (no coercion nulls)
    - Positive numeric NAV values
    - Deduplication on (amfi_code, date)
    """
    errors: list[str] = []
    actual_fh = str(actual_meta.get("fund_house", "")).strip()
    if expected_fund_house and expected_fund_house.upper() not in actual_fh.upper():
        errors.append(
            f"AMFI {amfi_code}: fund house mismatch (expected '{expected_fund_house}', got '{actual_fh}')"
        )
        return pd.DataFrame(), errors

    if not records:
        errors.append(f"AMFI {amfi_code}: empty NAV records array")
        return pd.DataFrame(), errors

    df = pd.DataFrame(records)
    if not {"date", "nav"}.issubset(df.columns):
        errors.append(f"AMFI {amfi_code}: missing required keys 'date'/'nav'")
        return pd.DataFrame(), errors

    df["amfi_code"] = str(amfi_code)
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df["fetched_at"] = datetime.now().isoformat(timespec="seconds")

    bad_dates = int(df["date"].isna().sum())
    bad_nav = int((df["nav"].isna() | (df["nav"] <= 0)).sum())
    dupes = int(df.duplicated(subset=["amfi_code", "date"]).sum())

    if bad_dates > 0:
        errors.append(f"AMFI {amfi_code}: {bad_dates} invalid date(s)")
    if bad_nav > 0:
        errors.append(f"AMFI {amfi_code}: {bad_nav} non-positive/invalid NAV(s)")
    if dupes > 0:
        df = df.drop_duplicates(subset=["amfi_code", "date"], keep="first")

    df = df.dropna(subset=["date", "nav"])
    df = df[df["nav"] > 0].copy()
    return df[["amfi_code", "date", "nav", "fetched_at"]], errors


def run_quality_checks(processed_dir: Path, db_path: Path | None = None) -> dict[str, Any]:
    """
    Non-destructive quality checks across processed CSVs and SQLite database.
    Returns structured summary dict without altering any file.
    """
    issues: list[str] = []
    total_rows = 0
    checked_files = 0

    for fname, req_cols in REQUIRED_CSV_COLUMNS.items():
        fpath = processed_dir / fname
        if not fpath.exists():
            issues.append(f"Missing processed file: {fname}")
            continue
        checked_files += 1
        df = pd.read_csv(fpath)
        total_rows += len(df)
        missing_cols = [c for c in req_cols if c not in df.columns]
        if missing_cols:
            issues.append(f"{fname}: missing required columns {missing_cols}")
            continue

        # Date validity checks
        for col in ("date", "month", "transaction_date", "portfolio_date"):
            if col in df.columns:
                bad = int(pd.to_datetime(df[col], errors="coerce").isna().sum())
                if bad > 0:
                    issues.append(f"{fname}: {bad} invalid date(s) in '{col}'")

        # NAV positivity & duplicates
        if fname == "clean_nav_history.csv":
            non_pos = int((pd.to_numeric(df["nav"], errors="coerce") <= 0).sum())
            dupes = int(df.duplicated(subset=["amfi_code", "date"]).sum())
            if non_pos > 0:
                issues.append(f"{fname}: {non_pos} non-positive NAV value(s)")
            if dupes > 0:
                issues.append(f"{fname}: {dupes} duplicate (amfi_code, date) row(s)")

        # Unique AMFI check on master
        if fname == "clean_fund_master.csv":
            dupes = int(df.duplicated(subset=["amfi_code"]).sum())
            if dupes > 0:
                issues.append(f"{fname}: {dupes} duplicate amfi_code row(s)")

    # Database integrity check (read-only!)
    db_ok = None
    if db_path is not None and db_path.exists():
        conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
        try:
            ic = conn.execute("PRAGMA integrity_check").fetchall()
            fks = conn.execute("PRAGMA foreign_key_check").fetchall()
            db_ok = (ic == [("ok",)] and len(fks) == 0)
            if ic != [("ok",)]:
                issues.append(f"SQLite integrity_check failed: {ic}")
            if fks:
                issues.append(f"SQLite foreign_key_check found {len(fks)} violation(s)")
        finally:
            conn.close()
    elif db_path is not None:
        issues.append(f"SQLite DB not found: {db_path.name}")
        db_ok = False

    return {
        "checked_files": checked_files,
        "total_rows": total_rows,
        "db_integrity_ok": db_ok,
        "validation_failures": len(issues),
        "issues": issues,
    }


def append_run_history(
    history_csv: Path,
    *,
    start_ts: str,
    end_ts: str,
    status: str,
    mode: str,
    records_processed: int = 0,
    records_inserted_or_updated: int = 0,
    records_skipped: int = 0,
    api_failures: int = 0,
    validation_failures: int = 0,
    error_message: str = "",
) -> str:
    """Append a structured execution record to logs/etl_run_history.csv."""
    history_csv.parent.mkdir(parents=True, exist_ok=True)
    run_id = uuid.uuid4().hex[:12]
    write_header = not history_csv.exists()
    row = {
        "run_id": run_id,
        "start_timestamp": start_ts,
        "end_timestamp": end_ts,
        "status": status,
        "mode": mode,
        "records_processed": records_processed,
        "records_inserted_or_updated": records_inserted_or_updated,
        "records_skipped": records_skipped,
        "api_failures": api_failures,
        "validation_failures": validation_failures,
        "error_message": error_message.replace("\n", " ")[:400],
    }
    with history_csv.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=RUN_HISTORY_COLUMNS)
        if write_header:
            writer.writeheader()
        writer.writerow(row)
    return run_id


def get_latest_successful_etl_run(history_csv: Path) -> dict[str, str] | None:
    """Return the latest row with status SUCCESS (or SUCCESS_WITH_SKIPS) from run history."""
    if not history_csv.exists():
        return None
    latest: dict[str, str] | None = None
    with history_csv.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("status", "").startswith("SUCCESS"):
                latest = row
    return latest
