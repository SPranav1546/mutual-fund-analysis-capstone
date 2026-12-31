"""
Bluestock Mutual Fund Analytics V2.0 (B2)
Cached data loaders reading exclusively from SQLite (read-only) and existing
processed/report CSVs. Never executes the ETL pipeline on page load.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import streamlit as st

from utils.database import DB_PATH, db_exists, get_database_summary, query_sql

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
LOG_DIR = PROJECT_ROOT / "logs"
RUN_HISTORY_CSV = LOG_DIR / "etl_run_history.csv"

RISK_FREE_ANNUAL = 0.065
TRADING_DAYS_PER_YEAR = 252
DAILY_RF = (1.0 + RISK_FREE_ANNUAL) ** (1.0 / TRADING_DAYS_PER_YEAR) - 1.0


def format_amfi(val: Any) -> str:
    """Display AMFI code cleanly as an identifier string (never '119599.0')."""
    if pd.isna(val):
        return "N/A"
    s = str(val).strip()
    try:
        return str(int(float(s)))
    except ValueError:
        return s


def _safe_read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def clear_all_caches() -> None:
    """Manual cache refresh action invoked only on explicit user click."""
    st.cache_data.clear()


@st.cache_data(ttl=300, show_spinner=False)
def load_db_overview() -> dict:
    return get_database_summary(DB_PATH)


@st.cache_data(ttl=300, show_spinner=False)
def load_latest_etl_run() -> dict[str, str] | None:
    if not RUN_HISTORY_CSV.exists():
        return None
    df = _safe_read_csv(RUN_HISTORY_CSV)
    if df.empty:
        return None
    return {k: str(v) for k, v in df.iloc[-1].to_dict().items()}


@st.cache_data(ttl=300, show_spinner=False)
def load_latest_successful_etl_run() -> dict[str, str] | None:
    if not RUN_HISTORY_CSV.exists():
        return None
    df = _safe_read_csv(RUN_HISTORY_CSV)
    if df.empty or "status" not in df.columns:
        return None
    ok = df[df["status"].astype(str).str.startswith("SUCCESS")]
    if ok.empty:
        return None
    return {k: str(v) for k, v in ok.iloc[-1].to_dict().items()}


@st.cache_data(ttl=300, show_spinner=False)
def load_fund_master() -> pd.DataFrame:
    df = _safe_read_csv(PROCESSED_DIR / "clean_fund_master.csv")
    if df.empty and db_exists():
        df = query_sql("SELECT * FROM dim_fund")
    if not df.empty and "amfi_code" in df.columns:
        df["amfi_code_str"] = df["amfi_code"].apply(format_amfi)
    return df


@st.cache_data(ttl=300, show_spinner=False)
def load_audit_status() -> pd.DataFrame:
    df = _safe_read_csv(PROCESSED_DIR / "scheme_code_audit.csv")
    if not df.empty and "amfi_code" in df.columns:
        df["amfi_code_str"] = df["amfi_code"].apply(format_amfi)
    return df


@st.cache_data(ttl=300, show_spinner=False)
def load_aum() -> pd.DataFrame:
    if db_exists():
        df = query_sql("SELECT aum_date AS date, fund_house, aum_lakh_crore, aum_crore, num_schemes FROM fact_aum")
    else:
        df = _safe_read_csv(PROCESSED_DIR / "clean_aum_by_fund_house.csv")
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df["year"] = df["date"].dt.year
    return df


@st.cache_data(ttl=300, show_spinner=False)
def load_sip_industry() -> pd.DataFrame:
    df = _safe_read_csv(PROCESSED_DIR / "clean_monthly_sip_inflows.csv")
    if not df.empty:
        df["month"] = pd.to_datetime(df["month"])
        df["year"] = df["month"].dt.year
    return df.sort_values("month") if not df.empty else df


@st.cache_data(ttl=300, show_spinner=False)
def load_folios() -> pd.DataFrame:
    df = _safe_read_csv(PROCESSED_DIR / "clean_industry_folio_count.csv")
    if not df.empty:
        df["month"] = pd.to_datetime(df["month"])
        df["year"] = df["month"].dt.year
    return df.sort_values("month") if not df.empty else df


@st.cache_data(ttl=300, show_spinner=False)
def load_category_inflows() -> pd.DataFrame:
    df = _safe_read_csv(PROCESSED_DIR / "clean_category_inflows.csv")
    if not df.empty:
        df["month"] = pd.to_datetime(df["month"])
    return df


@st.cache_data(ttl=300, show_spinner=False)
def load_nav_for_scheme(amfi_code: int | str) -> pd.DataFrame:
    code_str = format_amfi(amfi_code)
    if db_exists():
        df = query_sql(
            "SELECT nav_date AS date, nav FROM fact_nav WHERE amfi_code = ? ORDER BY nav_date",
            params=(code_str,),
        )
    else:
        raw = _safe_read_csv(PROCESSED_DIR / "clean_nav_history.csv")
        if raw.empty:
            return raw
        df = raw[raw["amfi_code"].apply(format_amfi) == code_str][["date", "nav"]].copy()
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")
    return df


@st.cache_data(ttl=300, show_spinner=False)
def load_nav_row_count() -> int:
    if db_exists():
        df = query_sql("SELECT COUNT(*) AS cnt FROM fact_nav")
        return int(df["cnt"].iloc[0])
    df = _safe_read_csv(PROCESSED_DIR / "clean_nav_history.csv")
    return len(df)


@st.cache_data(ttl=300, show_spinner=False)
def load_performance_bundle() -> dict[str, pd.DataFrame]:
    bundle = {
        "cagr": _safe_read_csv(PROCESSED_DIR / "cagr_analysis.csv"),
        "sharpe": _safe_read_csv(PROCESSED_DIR / "sharpe_ratio.csv"),
        "sortino": _safe_read_csv(PROCESSED_DIR / "sortino_ratio.csv"),
        "alpha_beta": _safe_read_csv(PROCESSED_DIR / "alpha_beta.csv"),
        "drawdown": _safe_read_csv(PROCESSED_DIR / "max_drawdown.csv"),
        "scorecard": _safe_read_csv(PROCESSED_DIR / "fund_scorecard.csv"),
        "supplied": _safe_read_csv(PROCESSED_DIR / "clean_scheme_performance.csv"),
    }
    for df in bundle.values():
        if not df.empty and "amfi_code" in df.columns:
            df["amfi_code_str"] = df["amfi_code"].apply(format_amfi)
    return bundle


@st.cache_data(ttl=300, show_spinner=False)
def load_risk_bundle() -> dict[str, pd.DataFrame]:
    var_df = _safe_read_csv(REPORTS_DIR / "var_cvar_report.csv")
    hhi_df = _safe_read_csv(REPORTS_DIR / "sector_hhi_report.csv")
    perf_df = _safe_read_csv(PROCESSED_DIR / "clean_scheme_performance.csv")
    insights_df = _safe_read_csv(REPORTS_DIR / "advanced_analytics_insights.csv")
    for df in (var_df, hhi_df, perf_df):
        if not df.empty and "amfi_code" in df.columns:
            df["amfi_code_str"] = df["amfi_code"].apply(format_amfi)
    return {
        "var_cvar": var_df,
        "hhi": hhi_df,
        "perf_meta": perf_df,
        "insights": insights_df,
    }


@st.cache_data(ttl=300, show_spinner=False)
def load_rolling_sharpe(amfi_code: int | str, window: int = 90) -> pd.DataFrame:
    """
    Compute rolling 90-observation Sharpe ratio consistent with D4/D6 methodology:
    Rf = 6.5% p.a. compounded daily to DAILY_RF, annualised by sqrt(252).
    Handles insufficient history and zero rolling std safely.
    """
    code_str = format_amfi(amfi_code)
    dr = _safe_read_csv(PROCESSED_DIR / "daily_returns.csv")
    if dr.empty:
        return pd.DataFrame()
    sub = dr[dr["amfi_code"].apply(format_amfi) == code_str].copy()
    if sub.empty:
        return pd.DataFrame()
    sub["date"] = pd.to_datetime(sub["date"])
    sub = sub.sort_values("date")
    sub["excess"] = pd.to_numeric(sub["daily_return"], errors="coerce") - DAILY_RF
    roll_mean = sub["excess"].rolling(window=window, min_periods=window).mean()
    roll_std = sub["excess"].rolling(window=window, min_periods=window).std(ddof=1)
    roll_std_safe = roll_std.where(roll_std > 0, np.nan)
    sub["rolling_sharpe_90d"] = (roll_mean / roll_std_safe) * np.sqrt(TRADING_DAYS_PER_YEAR)
    return sub[["date", "daily_return", "rolling_sharpe_90d"]].dropna(subset=["rolling_sharpe_90d"])


@st.cache_data(ttl=300, show_spinner=False)
def load_reference_recommendations() -> pd.DataFrame:
    df = _safe_read_csv(REPORTS_DIR / "fund_recommendations.csv")
    if not df.empty and "amfi_code" in df.columns:
        df["amfi_code_str"] = df["amfi_code"].apply(format_amfi)
    return df


@st.cache_data(ttl=300, show_spinner=False)
def get_recommendations_from_engine(risk_appetite: str, top_n: int = 3) -> pd.DataFrame:
    """Reuse existing recommender.py directly without duplicating ranking logic."""
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    from recommender import recommend_funds

    df = recommend_funds(risk_appetite, top_n=top_n).copy()
    if not df.empty and "amfi_code" in df.columns:
        df["amfi_code_str"] = df["amfi_code"].apply(format_amfi)
    return df


@st.cache_data(ttl=300, show_spinner=False)
def get_home_metrics() -> dict[str, Any]:
    """Compute real landing-page KPIs dynamically from existing project files."""
    master = load_fund_master()
    aum = load_aum()
    sip = load_sip_industry()
    folios = load_folios()
    audit = load_audit_status()
    nav_rows = load_nav_row_count()

    latest_aum = 0.0
    latest_aum_date = "N/A"
    if not aum.empty:
        latest_dt = aum["date"].max()
        latest_aum = float(aum.loc[aum["date"] == latest_dt, "aum_lakh_crore"].sum())
        latest_aum_date = latest_dt.strftime("%Y-%m-%d")

    latest_sip = float(sip["sip_inflow_crore"].iloc[-1]) if not sip.empty else 0.0
    latest_sip_dt = sip["month"].iloc[-1].strftime("%b %Y") if not sip.empty else "N/A"
    latest_folios = float(folios["total_folios_crore"].iloc[-1]) if not folios.empty else 0.0
    latest_folio_dt = folios["month"].iloc[-1].strftime("%b %Y") if not folios.empty else "N/A"

    audit_counts: dict[str, int] = {}
    if not audit.empty and "status" in audit.columns:
        audit_counts = audit["status"].astype(str).str.upper().value_counts().to_dict()

    return {
        "num_amcs": int(master["fund_house"].nunique()) if not master.empty else 0,
        "num_schemes": len(master),
        "nav_rows": nav_rows,
        "latest_aum_lakh_cr": latest_aum,
        "latest_aum_date": latest_aum_date,
        "latest_sip_cr": latest_sip,
        "latest_sip_date": latest_sip_dt,
        "latest_folios_cr": latest_folios,
        "latest_folio_date": latest_folio_dt,
        "audit_counts": audit_counts,
    }
