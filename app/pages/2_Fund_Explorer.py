"""
Bluestock Mutual Fund Analytics V2.0 — Page 2: Fund Explorer
Fund research interface with prominent search, mapping badges, and NAV history.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from utils.charts import line_nav_history
from utils.components import (
    init_page,
    render_compact_notice,
    render_empty_state,
    render_footer,
    render_page_header,
    render_scheme_panel,
    render_section_header,
    render_sidebar_shell,
    render_sidebar_status_footer,
)
from utils.data_loader import (
    load_audit_status,
    load_fund_master,
    load_nav_for_scheme,
    load_performance_bundle,
)

init_page("Fund Explorer")

master = load_fund_master()
audit = load_audit_status()
bundle = load_performance_bundle()
perf_meta = bundle["supplied"]
sharpe_df = bundle["sharpe"]
cagr_df = bundle["cagr"]

if master.empty:
    render_sidebar_shell()
    render_sidebar_status_footer()
    render_empty_state("Fund Master Missing", "clean_fund_master.csv could not be loaded.")
    st.stop()

df = master.copy()
if not perf_meta.empty and "risk_grade" in perf_meta.columns:
    df = df.merge(
        perf_meta[["amfi_code_str", "risk_grade", "aum_crore", "morningstar_rating"]],
        on="amfi_code_str",
        how="left",
    )
else:
    df["risk_grade"] = "Unknown"

if not audit.empty:
    df = df.merge(
        audit[["amfi_code_str", "status", "actual_scheme_name", "name_similarity_pct"]],
        on="amfi_code_str",
        how="left",
    )
else:
    df["status"] = "UNVERIFIED"
    df["actual_scheme_name"] = "Unavailable"
    df["name_similarity_pct"] = None

if not sharpe_df.empty:
    df = df.merge(sharpe_df[["amfi_code_str", "sharpe_ratio", "annual_volatility_pct"]], on="amfi_code_str", how="left")
if not cagr_df.empty:
    df = df.merge(cagr_df[["amfi_code_str", "cagr_1yr_pct", "cagr_3yr_pct"]], on="amfi_code_str", how="left")

df["status"] = df["status"].fillna("UNVERIFIED")
df["risk_grade"] = df["risk_grade"].fillna("Unknown")

# Sidebar Filters
render_sidebar_shell("Explorer Filters")
search_query = st.sidebar.text_input("Search Scheme Name or AMFI Code", value="", placeholder="e.g. 148567 or Large Cap")
amc_opts = sorted(df["fund_house"].dropna().unique().tolist())
cat_opts = sorted(df["category"].dropna().unique().tolist())
risk_opts = sorted(df["risk_grade"].dropna().unique().tolist())

sel_amcs = st.sidebar.multiselect("AMC / Fund House", options=amc_opts, default=amc_opts)
sel_cats = st.sidebar.multiselect("Category", options=cat_opts, default=cat_opts)
sel_risks = st.sidebar.multiselect("Risk Grade", options=risk_opts, default=risk_opts)
render_sidebar_status_footer()

filtered = df[
    df["fund_house"].isin(sel_amcs)
    & df["category"].isin(sel_cats)
    & df["risk_grade"].isin(sel_risks)
].copy()

if search_query.strip():
    q = search_query.strip().lower()
    filtered = filtered[
        filtered["scheme_name"].astype(str).str.lower().str.contains(q, regex=False)
        | filtered["amfi_code_str"].astype(str).str.contains(q, regex=False)
    ]

render_page_header(
    "Module 02 · Fund Research",
    "Fund Explorer",
    "Screen all 40 schemes by identity, category, and risk classification with AMFI mapping badges.",
    chips=[
        (f"{len(filtered)}/{len(df)} Matching", "navy"),
        ("0 Verified · 33 Mismatch · 7 Review", "amber"),
    ],
)

render_compact_notice(
    "<strong>Identity Notice:</strong> Treat the <strong>AMFI code</strong> as primary identifier. "
    "All scheme names and NAV histories remain <strong>provisional</strong> pending external MFAPI verification; "
    "NAV observations follow a weekday-only schedule."
)

if filtered.empty:
    st.warning("No schemes match your search or filter criteria. Clear the search box or broaden your filters.")
    render_empty_state("No Matching Schemes", f"Search query '{search_query}' returned 0 results.")
    render_footer()
    st.stop()

# Scheme selector prominently placed
render_section_header("Scheme Dossier", "Select any filtered scheme to inspect its metadata, NAV series, and AMFI audit status.", tag="Research View")

option_map = {
    f"{r['amfi_code_str']}  |  {r['scheme_name']}  [{r['status']}]": r["amfi_code_str"]
    for _, r in filtered.iterrows()
}
selected_label = st.selectbox("Select Scheme", options=list(option_map.keys()), label_visibility="collapsed")
selected_code = option_map[selected_label]
row = filtered[filtered["amfi_code_str"] == selected_code].iloc[0]

cagr3_str = f"{row['cagr_3yr_pct']:.2f}%" if pd.notna(row.get("cagr_3yr_pct")) else "N/A"
sh_str = f"{row['sharpe_ratio']:.3f}" if pd.notna(row.get("sharpe_ratio")) else "N/A"
exp_str = f"{row['expense_ratio_pct']:.2f}%" if pd.notna(row.get("expense_ratio_pct")) else "N/A"

render_scheme_panel(
    amfi_code=str(row["amfi_code_str"]),
    scheme_name=str(row["scheme_name"]),
    status=str(row["status"]),
    stats=[
        ("Fund House", str(row.get("fund_house", "N/A"))),
        ("Category / Plan", f"{row.get('category', 'N/A')} · {row.get('plan', 'N/A')}"),
        ("Risk Grade", str(row.get("risk_grade", "N/A"))),
        ("Expense Ratio", exp_str),
        ("3Y CAGR (Prov.)", cagr3_str),
        ("Val. Sharpe (Rf=6.5%)", sh_str),
    ],
)

tab_nav, tab_audit, tab_dir = st.tabs(["NAV History", "AMFI Mapping Audit", f"Filtered Directory ({len(filtered)})"])

with tab_nav:
    nav_df = load_nav_for_scheme(selected_code)
    if not nav_df.empty:
        date_min = nav_df["date"].min().date()
        date_max = nav_df["date"].max().date()
        st.caption(
            f"{len(nav_df):,} weekday-only observations · {date_min} to {date_max} · Latest NAV: ₹{nav_df['nav'].iloc[-1]:.2f}"
        )
        st.plotly_chart(line_nav_history(nav_df, f"AMFI {selected_code}"), width="stretch")
    else:
        render_empty_state("NAV Unavailable", f"No NAV observations found for AMFI {selected_code}.")

with tab_audit:
    a1, a2 = st.columns(2)
    with a1:
        st.markdown("**Supplied Master Record**")
        st.markdown(
            f"- **AMFI Code:** `{row['amfi_code_str']}`\n"
            f"- **Expected Name:** {row.get('scheme_name', 'N/A')}\n"
            f"- **Expected Fund House:** {row.get('fund_house', 'N/A')}\n"
            f"- **Sub-Category:** {row.get('sub_category', 'N/A')}"
        )
    with a2:
        st.markdown("**Live mfapi.in Audit Comparison**")
        sim = f"{row['name_similarity_pct']:.1f}%" if pd.notna(row.get("name_similarity_pct")) else "N/A"
        st.markdown(
            f"- **Audit Status:** `{row.get('status', 'UNVERIFIED')}`\n"
            f"- **Actual API Name:** {row.get('actual_scheme_name', 'N/A')}\n"
            f"- **Name Similarity:** {sim}\n"
            f"- **Policy:** Never treat unverified names as confirmed identities."
        )

with tab_dir:
    disp_cols = [
        "amfi_code_str",
        "scheme_name",
        "fund_house",
        "category",
        "plan",
        "risk_grade",
        "expense_ratio_pct",
        "cagr_3yr_pct",
        "sharpe_ratio",
        "status",
    ]
    avail = [c for c in disp_cols if c in filtered.columns]
    st.dataframe(
        filtered[avail].round(3).rename(
            columns={
                "amfi_code_str": "AMFI",
                "scheme_name": "Provisional Name",
                "fund_house": "Fund House",
                "category": "Category",
                "plan": "Plan",
                "risk_grade": "Risk",
                "expense_ratio_pct": "Exp %",
                "cagr_3yr_pct": "3Y CAGR %",
                "sharpe_ratio": "Val. Sharpe",
                "status": "AMFI Status",
            }
        ),
        width="stretch",
        hide_index=True,
        height=340,
    )

render_footer()
