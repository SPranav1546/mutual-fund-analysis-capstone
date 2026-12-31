"""
Bluestock Mutual Fund Analytics V2.0 — Page 5: Recommendations
Professional fund screening interface powered directly by recommender.py.
Zero duplicate ranking logic; exact 9/9 parity with reports/fund_recommendations.csv.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from utils.components import (
    init_page,
    render_compact_notice,
    render_empty_state,
    render_footer,
    render_page_header,
    render_rec_card,
    render_section_header,
    render_sidebar_shell,
    render_sidebar_status_footer,
)
from utils.data_loader import get_recommendations_from_engine, load_reference_recommendations

init_page("Recommendations")

RISK_DESCRIPTIONS = {
    "Low": "Targets schemes graded Low risk (liquid / gilt categories) oriented toward capital stability and lower drawdown.",
    "Moderate": "Targets schemes graded Moderate risk balancing long-horizon compounding against controlled downside volatility.",
    "High": "Targets schemes graded Moderately High, High, or Very High risk for higher volatility tolerance.",
}

render_sidebar_shell("Screening Profile")
risk_choice = st.sidebar.radio("Risk Appetite", options=["Low", "Moderate", "High"], index=1)
top_n = st.sidebar.slider("Schemes per Tier", min_value=1, max_value=5, value=3)
render_sidebar_status_footer()

render_page_header(
    "Module 05 · Fund Screener",
    "Educational Fund Recommendations",
    "Ranked directly by the standalone recommender.py engine using validated recomputed Sharpe ratios (Rf = 6.5% p.a.).",
    chips=[
        (f"Profile: {risk_choice}", "navy"),
        (f"Top {top_n}", "teal"),
        ("Educational Only", "amber"),
    ],
)

render_compact_notice(
    "<strong>Educational Disclaimer — NOT Personalised Investment Advice:</strong> "
    "Outputs reflect historical weekday-only NAV data and <strong>unverified AMFI mappings "
    "(33 MISMATCH, 7 REVIEW, 0 VERIFIED)</strong>. Suspicious supplied Sharpe values (7.68, 6.18, 5.14) "
    "are <strong>never</strong> used for ranking."
)

try:
    rec_df = get_recommendations_from_engine(risk_choice, top_n=top_n)
except Exception as exc:
    render_empty_state("Recommender Error", str(exc))
    render_footer()
    st.stop()

render_section_header(
    f"{risk_choice} Risk Profile — Top {len(rec_df)} Screened Schemes",
    RISK_DESCRIPTIONS[risk_choice],
    tag="Live Engine",
)

if rec_df.empty:
    render_empty_state("No Matching Schemes", f"Zero schemes matched the '{risk_choice}' risk profile.")
else:
    # Show crisp research cards (up to 3 per row)
    for row_start in range(0, len(rec_df), 3):
        chunk = rec_df.iloc[row_start : row_start + 3]
        cols = st.columns(len(chunk))
        for offset, (_, r) in enumerate(chunk.iterrows()):
            with cols[offset]:
                render_rec_card(
                    rank=row_start + offset + 1,
                    amfi_code=str(r["amfi_code_str"]),
                    scheme_name=str(r["scheme_name"]),
                    fund_house=str(r["fund_house"]),
                    risk_grade=str(r["risk_grade"]),
                    sharpe=float(r["sharpe_ratio"]),
                    cagr_3yr=float(r["cagr_3yr_pct"]) if pd.notna(r.get("cagr_3yr_pct")) else 0.0,
                    max_dd=float(r["max_drawdown_pct"]) if pd.notna(r.get("max_drawdown_pct")) else 0.0,
                    audit_status=str(r.get("amfi_audit_status", "UNVERIFIED")),
                )

    with st.expander("View detailed audit metrics for selected tier", expanded=False):
        detail_cols = [
            "amfi_code_str",
            "scheme_name",
            "fund_house",
            "risk_grade",
            "sharpe_ratio",
            "supplied_sharpe_ratio",
            "supplied_sharpe_flag",
            "cagr_3yr_pct",
            "max_drawdown_pct",
            "amfi_audit_status",
        ]
        avail = [c for c in detail_cols if c in rec_df.columns]
        st.dataframe(
            rec_df[avail].round(3).rename(
                columns={
                    "amfi_code_str": "AMFI",
                    "scheme_name": "Provisional Name",
                    "fund_house": "Fund House",
                    "risk_grade": "Risk",
                    "sharpe_ratio": "Validated Sharpe",
                    "supplied_sharpe_ratio": "Supplied (Ref)",
                    "supplied_sharpe_flag": "Flag",
                    "cagr_3yr_pct": "3Y CAGR %",
                    "max_drawdown_pct": "Max DD %",
                    "amfi_audit_status": "AMFI Status",
                }
            ),
            width="stretch",
            hide_index=True,
        )

# Full all-tier table + parity check
render_section_header(
    "All-Tier Comparison & CSV Parity Check",
    "Verifies live recommender.py output matches reports/fund_recommendations.csv.",
    tag="Audit Check",
)

all_live = []
for tier in ("Low", "Moderate", "High"):
    t_df = get_recommendations_from_engine(tier, top_n=3).copy()
    t_df.insert(0, "risk_appetite", tier)
    t_df.insert(1, "rank", range(1, len(t_df) + 1))
    all_live.append(t_df)
live_9 = pd.concat(all_live, ignore_index=True)
ref_9 = load_reference_recommendations()

if not ref_9.empty:
    if list(live_9["amfi_code_str"]) == list(ref_9["amfi_code_str"]):
        st.success("Verified: live `recommender.py` output matches `reports/fund_recommendations.csv` (9/9 AMFI codes and order identical).")
    else:
        st.warning("Live recommender output differs from saved `reports/fund_recommendations.csv`.")

summary_cols = ["risk_appetite", "rank", "amfi_code_str", "scheme_name", "fund_house", "risk_grade", "sharpe_ratio", "cagr_3yr_pct", "amfi_audit_status"]
st.dataframe(
    live_9[[c for c in summary_cols if c in live_9.columns]].round(3).rename(
        columns={
            "risk_appetite": "Tier",
            "rank": "Rank",
            "amfi_code_str": "AMFI",
            "scheme_name": "Provisional Name",
            "fund_house": "Fund House",
            "risk_grade": "Risk",
            "sharpe_ratio": "Val. Sharpe",
            "cagr_3yr_pct": "3Y CAGR %",
            "amfi_audit_status": "AMFI Status",
        }
    ),
    width="stretch",
    hide_index=True,
)

st.download_button(
    label="Download All-Tier Recommendations CSV",
    data=live_9.drop(columns=["amfi_code_str"], errors="ignore").to_csv(index=False).encode("utf-8"),
    file_name="bluestock_recommendations.csv",
    mime="text/csv",
)

render_footer()
