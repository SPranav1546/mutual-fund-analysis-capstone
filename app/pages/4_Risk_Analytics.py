"""
Bluestock Mutual Fund Analytics V2.0 — Page 4: Risk Analytics
Institutional downside-risk & concentration observatory.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from utils.charts import bar_hhi, bar_risk_grade_dist, bar_var_cvar, line_rolling_sharpe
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
from utils.data_loader import load_fund_master, load_risk_bundle, load_rolling_sharpe
from utils.theme import NEGATIVE, WARNING

init_page("Risk Analytics")

bundle = load_risk_bundle()
var_df = bundle["var_cvar"]
hhi_df = bundle["hhi"]
perf_meta = bundle["perf_meta"]
master = load_fund_master()

if var_df.empty and hhi_df.empty:
    render_sidebar_shell()
    render_sidebar_status_footer()
    render_empty_state("Risk Reports Missing", "var_cvar_report.csv and sector_hhi_report.csv were not found under reports/.")
    st.stop()

if not var_df.empty and not perf_meta.empty:
    var_enriched = var_df.merge(
        perf_meta[["amfi_code_str", "scheme_name", "fund_house", "category", "risk_grade"]],
        on="amfi_code_str",
        how="left",
    )
else:
    var_enriched = var_df.copy()

render_sidebar_shell("Risk Controls")
top_n = st.sidebar.slider("Schemes to Display (Top N)", min_value=5, max_value=34, value=15)
render_sidebar_status_footer()

render_page_header(
    "Module 04 · Risk Observatory",
    "Risk Analytics & Concentration",
    "Historical 95% daily VaR / CVaR, rolling 90-observation Sharpe ratio, and Equity sector HHI diagnostics.",
    chips=[
        (f"Top {top_n} View", "navy"),
        ("HHI: 0–10,000 Scale", "teal"),
        ("Single Holdings Snapshot", "amber"),
    ],
)

render_compact_notice(
    "<strong>Risk Basis:</strong> VaR/CVaR and Rolling 90-obs Sharpe use <strong>weekday-only NAV series</strong>. "
    "Sector HHI reflects a <strong>single snapshot dated 2025-12-31</strong> across 34 Equity schemes "
    "(6 Debt schemes excluded) on the <strong>0–10,000 percentage-squared scale</strong>. AMFI mappings remain provisional."
)

max_var_row = var_enriched.sort_values("var_95_loss_pct", ascending=False).iloc[0] if not var_enriched.empty else None
max_hhi_row = hhi_df.sort_values("hhi", ascending=False).iloc[0] if not hhi_df.empty else None
avg_hhi = float(hhi_df["hhi"].mean()) if not hhi_df.empty else 0.0
high_conc_cnt = int((hhi_df["hhi"] >= 2500).sum()) if not hhi_df.empty else 0

k1, k2, k3 = st.columns(3)
with k1:
    render_primary_kpi(
        "Peak 95% Daily VaR Loss",
        f"{max_var_row['var_95_loss_pct']:.2f}%" if max_var_row is not None else "N/A",
        f"AMFI {max_var_row['amfi_code_str']} · 5th percentile loss" if max_var_row is not None else "",
        accent="amber",
        value_color=WARNING,
    )
with k2:
    render_primary_kpi(
        "Peak 95% Daily CVaR Loss",
        f"{max_var_row['cvar_95_loss_pct']:.2f}%" if max_var_row is not None else "N/A",
        "Expected shortfall beyond VaR threshold",
        accent="neg",
        value_color=NEGATIVE,
    )
with k3:
    render_primary_kpi(
        "Peak Sector HHI",
        f"{max_hhi_row['hhi']:,.2f}" if max_hhi_row is not None else "N/A",
        f"AMFI {max_hhi_row['amfi_code_str']} · 0–10,000 scale" if max_hhi_row is not None else "",
        accent="navy",
    )

render_secondary_kpi_strip(
    [
        ("Avg Sector HHI (34 Eq.)", f"{avg_hhi:,.2f}", "Holdings: 2025-12-31"),
        ("High Concentration (≥2,500)", f"{high_conc_cnt} schemes", "Out of 34 Equity"),
        ("Rolling Window", "90 obs", "Rf=6.5% p.a. · √252"),
        ("Schemes Assessed", f"{len(var_enriched)}", "VaR / CVaR coverage"),
    ]
)

with st.expander("Methodology & Threshold Reference"):
    st.markdown(
        "- **Historical VaR (95%):** 5th percentile of observed daily returns, reported as positive daily loss %.\n"
        "- **CVaR (95% / Expected Shortfall):** Average loss across all days worse than the 95% VaR threshold.\n"
        "- **Rolling 90-Observation Sharpe:** `(rolling excess mean / rolling std) * sqrt(252)` with compounded daily "
        "`Rf` from `6.5%` p.a., `min_periods=90`, and zero-std protection.\n"
        "- **Sector HHI (0–10,000 percentage-squared scale):** `sum(w_i^2)` where `w_i` are percentage sector weights. "
        "`< 1,500` diversified · `1,500–2,500` moderate · `≥ 2,500` high concentration."
    )

render_section_header("Tail Loss & Sector Concentration", "Restrained colour coding highlights elevated downside risk and concentration.", tag="Diagnostics")
c1, c2 = st.columns(2)
with c1:
    if not var_enriched.empty:
        st.plotly_chart(bar_var_cvar(var_enriched, top_n=top_n), width="stretch")
with c2:
    if not hhi_df.empty:
        st.plotly_chart(bar_hhi(hhi_df, top_n=min(top_n, len(hhi_df))), width="stretch")

render_section_header("Rolling Risk-Adjusted Stability", "Inspect how 90-observation Sharpe evolved over the weekday-only NAV span.", tag="Time Series")
if not master.empty:
    sel_opts = {
        f"{r['amfi_code_str']}  |  {r['scheme_name']}": r["amfi_code_str"]
        for _, r in master.iterrows()
    }
    chosen_lbl = st.selectbox("Select Scheme for Rolling Sharpe", options=list(sel_opts.keys()), label_visibility="collapsed")
    chosen_code = sel_opts[chosen_lbl]
    roll_df = load_rolling_sharpe(chosen_code, window=90)
    if not roll_df.empty:
        st.plotly_chart(line_rolling_sharpe(roll_df, chosen_code), width="stretch")
    else:
        render_empty_state("Insufficient History", f"Not enough daily observations for rolling 90-obs Sharpe (AMFI {chosen_code}).")

if not perf_meta.empty and "risk_grade" in perf_meta.columns:
    render_section_header("Universe Risk Classification", "Distribution of the 40 supplied schemes across risk grades.", tag="Taxonomy")
    st.plotly_chart(bar_risk_grade_dist(perf_meta), width="stretch")

render_footer()
