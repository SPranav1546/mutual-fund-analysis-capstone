"""
Bluestock Mutual Fund Analytics V2.0 — Page 1: Industry Overview
Institutional market intelligence dashboard (10-AMC sample scope).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from utils.charts import (
    bar_aum_by_fund_house,
    bar_category_inflows,
    line_aum_trend,
    line_folio_growth,
    line_sip_trend,
)
from utils.components import (
    init_page,
    render_compact_notice,
    render_empty_state,
    render_footer,
    render_page_header,
    render_primary_kpi,
    render_secondary_kpi_strip,
    render_section_header,
    render_sidebar_shell,
    render_sidebar_status_footer,
)
from utils.data_loader import load_aum, load_category_inflows, load_folios, load_sip_industry

init_page("Industry Overview")

aum_df = load_aum()
sip_df = load_sip_industry()
folio_df = load_folios()
cat_df = load_category_inflows()

if aum_df.empty and sip_df.empty:
    render_sidebar_shell()
    render_sidebar_status_footer()
    render_empty_state("Industry Datasets Unavailable", "Verify SQLite database and data/processed/ files.")
    st.stop()

# Sidebar filters
render_sidebar_shell("Industry Filters")
all_amcs = sorted(aum_df["fund_house"].dropna().unique().tolist()) if not aum_df.empty else []
all_dates = sorted(aum_df["date"].dt.strftime("%Y-%m-%d").unique().tolist()) if not aum_df.empty else []
all_years = sorted(sip_df["year"].dropna().unique().tolist()) if not sip_df.empty else []

selected_date_str = st.sidebar.selectbox(
    "AUM Reporting Date",
    options=all_dates,
    index=len(all_dates) - 1 if all_dates else 0,
)
selected_amcs = st.sidebar.multiselect(
    "Fund Houses (10-AMC Sample)",
    options=all_amcs,
    default=all_amcs,
)
selected_years = st.sidebar.multiselect(
    "SIP & Folio Years",
    options=all_years,
    default=all_years,
)
render_sidebar_status_footer()

filtered_aum_trend = aum_df[aum_df["fund_house"].isin(selected_amcs)] if selected_amcs else pd.DataFrame()
filtered_aum_snapshot = (
    filtered_aum_trend[filtered_aum_trend["date"].dt.strftime("%Y-%m-%d") == selected_date_str]
    if not filtered_aum_trend.empty
    else pd.DataFrame()
)
filtered_sip = sip_df[sip_df["year"].isin(selected_years)] if selected_years else pd.DataFrame()
filtered_folios = folio_df[folio_df["year"].isin(selected_years)] if selected_years else pd.DataFrame()

render_page_header(
    "Module 01 · Market Intelligence",
    "Industry Overview",
    "10-AMC sample AUM positioning, SIP inflow momentum, folio expansion, and FY2025 category flows.",
    chips=[
        (f"Date: {selected_date_str}", "navy"),
        (f"{len(selected_amcs)}/{len(all_amcs)} AMCs", "teal"),
        ("Sample Scope Only", "amber"),
    ],
)

render_compact_notice(
    "<strong>Scope Disclosure:</strong> AUM reflects the project's <strong>10-AMC sample</strong> "
    "(latest ₹62.74 L Cr on 2025-12-31) — <strong>not</strong> total Indian MF industry AUM. "
    "Category inflows cover <strong>FY2025 (Apr 2024–Mar 2025) only</strong>."
)

# Tiered KPI hierarchy
sample_aum_val = float(filtered_aum_snapshot["aum_lakh_crore"].sum()) if not filtered_aum_snapshot.empty else 0.0
latest_sip = float(filtered_sip["sip_inflow_crore"].iloc[-1]) if not filtered_sip.empty else 0.0
sip_lbl = filtered_sip["month"].iloc[-1].strftime("%b %Y") if not filtered_sip.empty else "No data"
latest_fol = float(filtered_folios["total_folios_crore"].iloc[-1]) if not filtered_folios.empty else 0.0
fol_lbl = filtered_folios["month"].iloc[-1].strftime("%b %Y") if not filtered_folios.empty else "No data"
fy25_total = float(cat_df["net_inflow_crore"].sum()) if not cat_df.empty else 0.0

k1, k2, k3 = st.columns(3)
with k1:
    render_primary_kpi("Selected 10-AMC Sample AUM", f"₹{sample_aum_val:.2f} L Cr", f"{len(selected_amcs)} AMC(s) · {selected_date_str}", "navy")
with k2:
    render_primary_kpi("Latest Monthly SIP Inflow", f"₹{latest_sip:,.0f} Cr", sip_lbl, "blue")
with k3:
    render_primary_kpi("Latest Total Folios", f"{latest_fol:.2f} Cr", f"{fol_lbl} · Irregular series", "teal")

top_amc_row = filtered_aum_snapshot.sort_values("aum_lakh_crore", ascending=False).iloc[0] if not filtered_aum_snapshot.empty else None
render_secondary_kpi_strip(
    [
        ("Leading Sample AMC", str(top_amc_row["fund_house"]) if top_amc_row is not None else "N/A", f"₹{top_amc_row['aum_lakh_crore']:.2f} L Cr" if top_amc_row is not None else "—"),
        ("FY25 Net Category Inflow", f"₹{fy25_total:,.0f} Cr", "Apr 2024 – Mar 2025"),
        ("SIP Years Shown", f"{len(selected_years)} yr(s)", "Monthly observations"),
        ("Reporting Dates", f"{filtered_aum_trend['date'].nunique() if not filtered_aum_trend.empty else 0}", "AUM snapshots"),
    ]
)

# Main AUM Analysis
render_section_header("AUM Composition & Trajectory", "Compare AMC share inside the 10-AMC sample across reporting dates.", tag="AUM")
col1, col2 = st.columns([1.05, 1.0])
with col1:
    if not filtered_aum_snapshot.empty:
        st.plotly_chart(bar_aum_by_fund_house(filtered_aum_snapshot, selected_date_str), width="stretch")
    else:
        render_empty_state("No AUM Snapshot", "Select at least one fund house to display AUM composition.")
with col2:
    if not filtered_aum_trend.empty:
        st.plotly_chart(line_aum_trend(filtered_aum_trend), width="stretch")
    else:
        render_empty_state("No AUM Trend", "Select at least one fund house to plot the trajectory.")

# Secondary SIP & Folio Trends
render_section_header("SIP Momentum & Folio Expansion", "Long-run industry adoption indicators (Jan 2022 – Dec 2025).", tag="Flows & Reach")
col3, col4 = st.columns(2)
with col3:
    if not filtered_sip.empty:
        st.plotly_chart(line_sip_trend(filtered_sip), width="stretch")
    else:
        render_empty_state("No SIP Data", "Select at least one year in the sidebar filter.")
with col4:
    if not filtered_folios.empty:
        st.plotly_chart(line_folio_growth(filtered_folios), width="stretch")
    else:
        render_empty_state("No Folio Data", "Select at least one year in the sidebar filter.")

# Category Inflows & AMC Ranking
render_section_header("Category Flows & Sample Ranking", "FY2025 net inflows alongside fund-house share inside the selected sample.", tag="Breakdown")
col5, col6 = st.columns([1.3, 1.0])
with col5:
    if not cat_df.empty:
        st.plotly_chart(bar_category_inflows(cat_df), width="stretch")
    else:
        render_empty_state("No Category Flow Data", "FY2025 category inflow CSV is unavailable.")
with col6:
    if not filtered_aum_snapshot.empty:
        rank_df = (
            filtered_aum_snapshot[["fund_house", "aum_lakh_crore", "num_schemes"]]
            .sort_values("aum_lakh_crore", ascending=False)
            .reset_index(drop=True)
        )
        rank_df.insert(0, "Rank", range(1, len(rank_df) + 1))
        total_sel = rank_df["aum_lakh_crore"].sum()
        rank_df["Sample Share %"] = (rank_df["aum_lakh_crore"] / total_sel * 100.0).round(2) if total_sel > 0 else 0.0
        st.dataframe(
            rank_df.rename(
                columns={
                    "fund_house": "Fund House (Sample)",
                    "aum_lakh_crore": "AUM (₹ L Cr)",
                    "num_schemes": "Schemes",
                }
            ),
            width="stretch",
            hide_index=True,
            height=395,
        )
    else:
        render_empty_state("No AMCs Selected", "Choose at least one fund house to view rankings.")

render_footer()
