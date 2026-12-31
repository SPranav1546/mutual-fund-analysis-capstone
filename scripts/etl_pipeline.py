"""
Bluestock Fintech - Mutual Fund Analytics Capstone (V2.0 / B1)
Unified ETL Pipeline Orchestrator

Orchestrates existing project ETL scripts (preserving their root locations)
using pathlib.Path, structured logging, holiday awareness, verified AMFI
mapping gating, quality validation checks, run-history CSV logging, and
meaningful exit codes.

Usage:
    python scripts/etl_pipeline.py --check-only
    python scripts/etl_pipeline.py --quality-check --skip-db
    python scripts/etl_pipeline.py --date 2026-01-26 --fetch-live --skip-db
    python scripts/etl_pipeline.py --fetch-live --quality-check --include-metrics

Exit codes:
    0 - All requested stages succeeded.
    1 - A core pipeline stage or quality check failed.
    2 - Prerequisite / configuration error (missing files or scripts).
    3 - Offline pipeline succeeded, but optional live fetch warned/failed.
"""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import Sequence

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from etl_checks import (
    API_BASE_URL,
    append_run_history,
    classify_execution_day,
    fetch_json_with_retry,
    get_verified_amfi_codes,
    run_quality_checks,
    validate_nav_records,
)

PROJECT_ROOT = SCRIPTS_DIR.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CONFIG_DIR = PROJECT_ROOT / "config"
LOG_DIR = PROJECT_ROOT / "logs"

HOLIDAYS_CSV = CONFIG_DIR / "holidays.csv"
AUDIT_CSV = PROCESSED_DIR / "scheme_code_audit.csv"
RUN_HISTORY_CSV = LOG_DIR / "etl_run_history.csv"
SCHEMA_FILE = PROJECT_ROOT / "sql" / "schema.sql"
FALLBACK_SCHEMA_FILE = PROJECT_ROOT / "schema.sql"
DB_FILE = PROJECT_ROOT / "bluestock_mf.db"

REQUIRED_RAW_SUFFIXES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]

CORE_STEPS = [
    ("Data Ingestion", "data_ingestion.py"),
    ("AMFI Code Validation", "amfi_code_validation.py"),
    ("Data Cleaning", "data_cleaning.py"),
]

DB_STEPS = [
    ("SQLite Database Load", "database_loader.py"),
    ("Analytical SQL Verification", "run_sql_queries.py"),
]

METRIC_STEPS = [
    ("Daily Returns", "daily_returns.py"),
    ("CAGR Analysis", "cagr_analysis.py"),
    ("Sharpe Ratio", "sharpe_ratio.py"),
    ("Sortino Ratio", "sortino_ratio.py"),
    ("Alpha & Beta Analysis", "alpha_beta_analysis.py"),
    ("Maximum Drawdown", "max_drawdown.py"),
    ("Composite Fund Scorecard", "fund_scorecard.py"),
    ("Benchmark Comparison & Tracking Error", "benchmark_comparison.py"),
]


def configure_logging(verbose: bool = False) -> logging.Logger:
    """Configure console and daily file logging."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOG_DIR / f"etl_pipeline_{datetime.now().strftime('%Y%m%d')}.log"

    logger = logging.getLogger("bluestock_etl")
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    console.setFormatter(fmt)

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(fmt)

    logger.addHandler(console)
    logger.addHandler(file_handler)
    logger.info("Log file: %s", log_file)
    return logger


def validate_prerequisites(
    steps: Sequence[tuple[str, str]],
    check_db_schema: bool,
    logger: logging.Logger,
) -> bool:
    """Verify raw CSVs, scripts, and schema exist before running."""
    ok = True

    if not RAW_DIR.exists():
        logger.error("Raw data directory missing: %s", RAW_DIR)
        return False

    missing_raw = [s for s in REQUIRED_RAW_SUFFIXES if not list(RAW_DIR.glob(f"*{s}"))]
    if missing_raw:
        logger.error("Missing raw CSV dataset(s): %s", ", ".join(missing_raw))
        ok = False
    else:
        logger.info("Raw data check passed: all %d expected CSVs present.", len(REQUIRED_RAW_SUFFIXES))

    missing_scripts = [f"{lbl} ({fn})" for lbl, fn in steps if not (PROJECT_ROOT / fn).exists()]
    if missing_scripts:
        logger.error("Missing pipeline script(s): %s", ", ".join(missing_scripts))
        ok = False
    else:
        logger.info("Script check passed: all %d target scripts present.", len(steps))

    if check_db_schema:
        if SCHEMA_FILE.exists():
            logger.info("Schema file found: %s", SCHEMA_FILE)
        elif FALLBACK_SCHEMA_FILE.exists():
            logger.info("Fallback schema file found: %s", FALLBACK_SCHEMA_FILE)
        else:
            logger.error("Missing SQL schema file (checked sql/schema.sql and schema.sql).")
            ok = False

    if DB_FILE.exists():
        logger.info("Existing SQLite DB detected: %s (%.2f MB)", DB_FILE.name, DB_FILE.stat().st_size / (1024 * 1024))
    return ok


def run_step(
    label: str,
    script_name: str,
    logger: logging.Logger,
    timeout_sec: int = 300,
) -> tuple[bool, float]:
    """Execute one existing script in PROJECT_ROOT with logging and timeout."""
    script_path = PROJECT_ROOT / script_name
    logger.info("START: %s (%s)", label, script_name)
    start = time.monotonic()

    try:
        completed = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired:
        elapsed = time.monotonic() - start
        logger.error("TIMEOUT: %s exceeded %ds (%.2fs).", label, timeout_sec, elapsed)
        return False, elapsed
    except OSError as exc:
        elapsed = time.monotonic() - start
        logger.error("OS ERROR launching %s: %s", script_name, exc)
        return False, elapsed

    elapsed = time.monotonic() - start
    if completed.stdout:
        for line in completed.stdout.splitlines():
            logger.debug("[%s] %s", script_name, line)
    if completed.stderr:
        for line in completed.stderr.splitlines():
            logger.warning("[%s stderr] %s", script_name, line)

    if completed.returncode != 0:
        logger.error("FAILED: %s exited with code %d (%.2fs).", label, completed.returncode, elapsed)
        return False, elapsed

    logger.info("DONE: %s (%.2fs)", label, elapsed)
    return True, elapsed


def run_verified_live_fetch(
    target_date: date,
    logger: logging.Logger,
) -> tuple[int, int, int, int, list[str]]:
    """
    Holiday-aware & verified-AMFI-gated live NAV fetch.
    Returns (inserted, skipped, api_failures, validation_failures, messages).
    Never overwrites existing fund-specific records with unverified schemes.
    """
    day_kind, reason = classify_execution_day(target_date, HOLIDAYS_CSV)
    logger.info("Execution calendar check (%s): %s - %s", target_date.isoformat(), day_kind, reason)

    if day_kind == "WEEKEND":
        logger.info("Skipping live NAV fetch on weekend (no synthetic weekend NAV fabrication).")
        return 0, 1, 0, 0, [f"Skipped live fetch: {reason}"]

    if day_kind == "HOLIDAY":
        logger.info("Skipping live NAV fetch on configured exchange holiday: %s", reason)
        return 0, 1, 0, 0, [f"Skipped live fetch (HOLIDAY): {reason}"]

    verified_schemes, audit_counts = get_verified_amfi_codes(AUDIT_CSV)
    logger.info("AMFI audit status summary: %s", audit_counts)

    if not verified_schemes:
        msg = (
            "0 VERIFIED AMFI scheme mappings found; automatic fund-specific live NAV updates "
            "are safely SKIPPED. Existing historical data preserved. "
            "Run 'python live_nav_fetch.py' manually for isolated sample API testing (125497, 119018)."
        )
        logger.warning(msg)
        return 0, 40, 0, 0, [msg]

    # Only executed when upstream audit explicitly marks codes VERIFIED
    inserted = 0
    skipped = 0
    api_failures = 0
    val_failures = 0
    msgs: list[str] = []
    live_dir = RAW_DIR / "live_verified"
    live_dir.mkdir(parents=True, exist_ok=True)

    for scheme in verified_schemes:
        code = scheme["amfi_code"]
        url = f"{API_BASE_URL}/{code}"
        try:
            payload = fetch_json_with_retry(url, timeout=20, max_retries=3, backoff_sec=1.5, logger=logger)
            df, errs = validate_nav_records(
                payload.get("data", []),
                amfi_code=code,
                expected_fund_house=scheme["expected_fund_house"],
                actual_meta=payload.get("meta", {}),
            )
            if errs:
                val_failures += len(errs)
                for e in errs:
                    logger.error("Validation failed: %s", e)
                    msgs.append(e)
                skipped += 1
                continue
            out_file = live_dir / f"verified_nav_{code}.csv"
            df.to_csv(out_file, index=False)
            inserted += len(df)
            logger.info("Validated live NAV saved for VERIFIED AMFI %s (%d rows) -> %s", code, len(df), out_file)
        except Exception as exc:
            api_failures += 1
            logger.error("Live fetch failed for VERIFIED AMFI %s: %s", code, exc)
            msgs.append(f"API failure for {code}: {exc}")

    return inserted, skipped, api_failures, val_failures, msgs


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Bluestock Mutual Fund Analytics unified ETL orchestrator (V2.0).",
    )
    parser.add_argument(
        "--fetch-live",
        action="store_true",
        help="Run holiday-aware, verified-AMFI-gated live NAV check before offline ETL.",
    )
    parser.add_argument(
        "--skip-db",
        action="store_true",
        help="Skip SQLite database reload and SQL query verification.",
    )
    parser.add_argument(
        "--skip-offline",
        action="store_true",
        help="Skip running ingestion/cleaning scripts (useful for fast holiday/quality checks).",
    )
    parser.add_argument(
        "--include-metrics",
        action="store_true",
        help="Also run Day 3 performance analytics scripts after ETL.",
    )
    parser.add_argument(
        "--quality-check",
        action="store_true",
        help="Run non-destructive CSV + SQLite integrity quality checks.",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Validate prerequisites & calendar only; do not execute scripts or modify data.",
    )
    parser.add_argument(
        "--date",
        type=str,
        default=None,
        help="Override execution date (YYYY-MM-DD) for holiday/weekend testing.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=300,
        help="Per-step timeout in seconds (default: 300).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Echo full child-script stdout to console.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    logger = configure_logging(verbose=args.verbose)
    start_ts = datetime.now().isoformat(timespec="seconds")

    try:
        target_date = datetime.strptime(args.date, "%Y-%m-%d").date() if args.date else date.today()
    except ValueError:
        logger.error("Invalid --date value '%s'. Expected YYYY-MM-DD.", args.date)
        return 2

    mode_parts = []
    if args.check_only:
        mode_parts.append("check_only")
    if args.fetch_live:
        mode_parts.append("fetch_live")
    if args.skip_offline:
        mode_parts.append("skip_offline")
    if args.skip_db:
        mode_parts.append("skip_db")
    if args.include_metrics:
        mode_parts.append("include_metrics")
    if args.quality_check:
        mode_parts.append("quality_check")
    mode = ",".join(mode_parts) or "standard"

    logger.info("============================================================")
    logger.info("BLUESTOCK MUTUAL FUND ANALYTICS V2.0 - UNIFIED ETL PIPELINE")
    logger.info("============================================================")
    logger.info("Project root: %s | Target date: %s | Mode: %s", PROJECT_ROOT, target_date.isoformat(), mode)

    planned_steps: list[tuple[str, str]] = []
    if not args.skip_offline:
        planned_steps.extend(CORE_STEPS)
    if not args.skip_db and not args.skip_offline:
        planned_steps.extend(DB_STEPS)
    if args.include_metrics and not args.skip_offline:
        planned_steps.extend(METRIC_STEPS)

    # Deduplicate while preserving order
    deduped_steps: list[tuple[str, str]] = []
    seen: set[str] = set()
    for lbl, fn in planned_steps:
        if fn not in seen:
            seen.add(fn)
            deduped_steps.append((lbl, fn))

    if not validate_prerequisites(deduped_steps, check_db_schema=not args.skip_db, logger=logger):
        append_run_history(
            RUN_HISTORY_CSV,
            start_ts=start_ts,
            end_ts=datetime.now().isoformat(timespec="seconds"),
            status="FAILED_PREREQUISITES",
            mode=mode,
            validation_failures=1,
            error_message="Missing required raw CSV, script, or schema.",
        )
        return 2

    if args.check_only:
        day_kind, reason = classify_execution_day(target_date, HOLIDAYS_CSV)
        verified, counts = get_verified_amfi_codes(AUDIT_CSV)
        logger.info("Calendar check (%s): %s - %s", target_date.isoformat(), day_kind, reason)
        logger.info("AMFI verified count: %d | Audit counts: %s", len(verified), counts)
        logger.info("Check-only mode complete: %d step(s) validated, no files modified.", len(deduped_steps))
        for idx, (lbl, fn) in enumerate(deduped_steps, start=1):
            logger.info("  [%d] %s -> %s", idx, lbl, fn)
        return 0

    inserted = 0
    skipped = 0
    api_failures = 0
    val_failures = 0
    notes: list[str] = []
    live_warning = False
    executed_ok = 0
    records_processed = 0
    total_start = time.monotonic()

    # 1. Optional holiday-aware, verified-AMFI-gated live fetch
    if args.fetch_live:
        ins, skp, af, vf, msgs = run_verified_live_fetch(target_date, logger)
        inserted += ins
        skipped += skp
        api_failures += af
        val_failures += vf
        notes.extend(msgs)
        if af > 0 or vf > 0:
            live_warning = True

    # 2. Offline ETL / DB / Metrics steps
    try:
        for lbl, fn in deduped_steps:
            ok, _ = run_step(lbl, fn, logger=logger, timeout_sec=args.timeout)
            if not ok:
                end_ts = datetime.now().isoformat(timespec="seconds")
                append_run_history(
                    RUN_HISTORY_CSV,
                    start_ts=start_ts,
                    end_ts=end_ts,
                    status="FAILED",
                    mode=mode,
                    records_processed=records_processed,
                    records_inserted_or_updated=inserted,
                    records_skipped=skipped,
                    api_failures=api_failures,
                    validation_failures=val_failures + 1,
                    error_message=f"Step failed: {lbl} ({fn})",
                )
                return 1
            executed_ok += 1
    except KeyboardInterrupt:
        append_run_history(
            RUN_HISTORY_CSV,
            start_ts=start_ts,
            end_ts=datetime.now().isoformat(timespec="seconds"),
            status="INTERRUPTED",
            mode=mode,
            error_message="Interrupted by user",
        )
        return 1

    # 3. Non-destructive quality checks
    if args.quality_check:
        qc = run_quality_checks(PROCESSED_DIR, db_path=DB_FILE)
        records_processed = qc["total_rows"]
        val_failures += qc["validation_failures"]
        logger.info(
            "QUALITY CHECK: files=%d | rows=%d | db_integrity_ok=%s | failures=%d",
            qc["checked_files"],
            qc["total_rows"],
            qc["db_integrity_ok"],
            qc["validation_failures"],
        )
        for iss in qc["issues"]:
            logger.error("  QUALITY ISSUE: %s", iss)
            notes.append(iss)
        if qc["validation_failures"] > 0:
            append_run_history(
                RUN_HISTORY_CSV,
                start_ts=start_ts,
                end_ts=datetime.now().isoformat(timespec="seconds"),
                status="FAILED_QUALITY",
                mode=mode,
                records_processed=records_processed,
                records_inserted_or_updated=inserted,
                records_skipped=skipped,
                api_failures=api_failures,
                validation_failures=val_failures,
                error_message="; ".join(qc["issues"][:5]),
            )
            return 1

    elapsed = time.monotonic() - total_start
    status = "SUCCESS_WITH_SKIPS" if (skipped > 0 and not live_warning) else ("SUCCESS_LIVE_WARN" if live_warning else "SUCCESS")
    run_id = append_run_history(
        RUN_HISTORY_CSV,
        start_ts=start_ts,
        end_ts=datetime.now().isoformat(timespec="seconds"),
        status=status,
        mode=mode,
        records_processed=records_processed,
        records_inserted_or_updated=inserted,
        records_skipped=skipped,
        api_failures=api_failures,
        validation_failures=val_failures,
        error_message="; ".join(notes[:3]),
    )
    logger.info("============================================================")
    logger.info("PIPELINE SUMMARY: run_id=%s | status=%s | %d/%d steps in %.2fs", run_id, status, executed_ok, len(deduped_steps), elapsed)
    logger.info("Run history recorded: %s", RUN_HISTORY_CSV)
    logger.info("============================================================")

    return 3 if live_warning else 0


if __name__ == "__main__":
    sys.exit(main())
