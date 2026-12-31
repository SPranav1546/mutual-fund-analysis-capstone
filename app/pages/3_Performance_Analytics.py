"""
Bluestock Mutual Fund Analytics V2.0 — Page 3: Performance Analytics
Investment research interface using validated D4 formulas exclusively.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from utils.charts import bar_alpha_beta_scatter, bar_metric_comparison, scatter_risk_return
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
from utils.data_loader import load_audit_status, load_performance_bundle
from utils.theme import NEGATIVE, POSITIVE

init_page("Performance Analytics")

bundle = load_performance_bundle()
sharpe = bundle["sharpe"]
cagr = bundle["cagr"]
sortino = bundle["sortino"]
alpha_beta = bundle["alpha_beta"]
drawdown = bundle["drawdown"]
scorecard = bundle["scorecard"]
audit = load_audit_status()

if sharpe.empty or cagr.empty:
    render_sidebar_shell()
    render_sidebar_status_footer()
    render_empty_state("Performance Outputs Missing", "Validated CSVs were not found under data/processed/.")
    st.stop()

df = sharpe[
    [
        "amfi_code_str",
        "scheme_name",
        "fund_house",
        "category",
        "annual_return_pct",
        "annual_volatility_pct",
        "sharpe_ratio",
        "supplied_sharpe_ratio",
        "supplied_sharpe_flag",
    ]
].merge(
    cagr[["amfi_code_str", "cagr_1yr_pct", "cagr_3yr_pct", "cagr_5yr_pct", "history_years"]],
    on="amfi_code_str",
    how="left",
)
if not sortino.empty:
    df = df.merge(sortino[["amfi_code_str", "sortino_ratio", "downside_deviation_pct"]], on="amfi_code_str", how="left")
if not alpha_beta.empty:
    df = df.merge(
        alpha_beta[["amfi_code_str", "alpha_annual_pct", "beta", "r_squared", "benchmark_used", "low_r2_warning"]],
        on="amfi_code_str",
        how="left",
    )
if not drawdown.empty:
    df = df.merge(drawdown[["amfi_code_str", "max_drawdown_pct"]], on="amfi_code_str", how="left")
if not scorecard.empty:
    df = df.merge(scorecard[["amfi_code_str", "fund_score", "score_rank"]], on="amfi_code_str", how="left")
if not audit.empty:
    df = df.merge(audit[["amfi_code_str", "status"]].rename(columns={"status": "amfi_audit_status"}), on="amfi_code_str", how="left")
else:
    df["amfi_audit_status"] = "UNVERIFIED"

# Sidebar controls
render_sidebar_shell("Performance Filters")
cat_opts = sorted(df["category"].dropna().unique().tolist())
amc_opts = sorted(df["fund_house"].dropna().unique().tolist())
sel_cats = st.sidebar.multiselect("Category", options=cat_opts, default=cat_opts)
sel_amcs = st.sidebar.multiselect("Fund House", options=amc_opts, default=amc_opts)
sort_metric = st.sidebar.selectbox(
    "Rank Scorecard By",
    options=["sharpe_ratio", "sortino_ratio", "cagr_3yr_pct", "fund_score", "alpha_annual_pct"],
    format_func=lambda k: {
        "sharpe_ratio": "Validated Sharpe Ratio",
        "sortino_ratio": "Sortino Ratio (MAR=Rf)",
        "cagr_3yr_pct": "3-Year CAGR (%)",
        "fund_score": "Composite Fund Score",
        "alpha_annual_pct": "Exploratory Alpha (%)",
    }.get(k, k),
)
render_sidebar_status_footer()

filtered = df[df["category"].isin(sel_cats) & df["fund_house"].isin(sel_amcs)].copy()
filtered = filtered.sort_values(sort_metric, ascending=False)

render_page_header(
    "Module 03 · Investment Research",
    "Performance Analytics",
    "Recomputed CAGR, Sharpe (Rf = 6.5% p.a.), Sortino (MAR = Rf), exploratory CAPM Alpha/Beta, and composite scorecard.",
    chips=[
        (f"{len(filtered)} Schemes", "navy"),
        ("Rf = 6.5% p.a. · 252 obs", "teal"),
        ("5Y CAGR: NULL", "amber"),
    ],
)

render_compact_notice(
    "<strong>Methodology Safeguard:</strong> Supplied Liquid-fund Sharpe values "
    "<strong>7.68, 6.18, and 5.14</strong> equal 3Y returns and are <strong>excluded</strong> from validated rankings. "
    "5Y CAGR is <strong>NULL</strong> (~4.40 yrs history) · benchmark <strong>R² &lt; 0.01</strong> across all 40 schemes · "
    "AMFI mappings remain provisional (33 MISMATCH, 7 REVIEW, 0 VERIFIED)."
)

if filtered.empty:
    render_empty_state("No Matching Funds", "Broaden the Category or Fund House filters in the sidebar.")
    render_footer()
    st.stop()

top_sh = filtered.sort_values("sharpe_ratio", ascending=False).iloc[0]
med_cagr = float(filtered["cagr_3yr_pct"].median())
susp_cnt = int((filtered["supplied_sharpe_flag"] == "SUSPICIOUS_EQUALS_3Y_RETURN").sum())
avg_r2 = float(filtered["r_squared"].mean()) if "r_squared" in filtered.columns else 0.0

k1, k2, k3 = st.columns(3)
with k1:
    sh_val = float(top_sh["sharpe_ratio"])
    render_primary_kpi(
        "Top Validated Sharpe",
        f"{sh_val:.3f}",
        f"AMFI {top_sh['amfi_code_str']} · Provisional identity",
        accent="pos" if sh_val >= 0 else "neg",
        value_color=POSITIVE if sh_val >= 0 else NEGATIVE,
    )
with k2:
    render_primary_kpi(
        "Median 3-Year CAGR",
        f"{med_cagr:.2f}%",
        f"{len(filtered)} scheme(s) in current universe",
        accent="blue",
    )
with k3:
    render_primary_kpi(
        "Flagged Supplied Sharpe",
        f"{susp_cnt}",
        "Excluded from validated rankings (audit tab)",
        accent="amber",
    )

render_secondary_kpi_strip(
    [
        ("Avg Benchmark R²", f"{avg_r2:.4f}", "All 40 < 0.01 (exploratory)"),
        ("Risk-Free Rate", "6.50% p.a.", "Compounded daily"),
        ("5-Year CAGR", "NULL", "~4.40 yrs history (<5y)"),
        ("Composite Score", "Alpha Excluded", "4 validated pillars"),
    ]
)

tab1, tab2, tab3, tab4 = st.tabs(["Risk vs Return", "Sharpe & Sortino", "CAPM Alpha / Beta (Expl.)", "Supplied Anomaly Audit"])
with tab1:
    st.plotly_chart(scatter_risk_return(filtered), width="stretch")
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            bar_metric_comparison(
                filtered,
                "sharpe_ratio",
                "Top 12 — Validated Sharpe Ratio",
                "Rf = 6.5% p.a. compounded daily · Green positive / red negative",
                "Sharpe Ratio",
            ),
            width="stretch",
        )
    with c2:
        if "sortino_ratio" in filtered.columns:
            st.plotly_chart(
                bar_metric_comparison(
                    filtered,
                    "sortino_ratio",
                    "Top 12 — Sortino Ratio (MAR = Rf)",
                    "LPM2 downside deviation · Weekday-only NAV series",
                    "Sortino Ratio",
                ),
                width="stretch",
            )
with tab3:
    if {"alpha_annual_pct", "beta"}.issubset(filtered.columns):
        st.plotly_chart(bar_alpha_beta_scatter(filtered), width="stretch")
        with st.expander("Why CAPM Alpha & Beta are labelled exploratory"):
            st.markdown(
                "- Beta is computed as `Cov(R_fund, R_bench) / Var(R_bench)` over date-aligned excess returns "
                "(matches OLS slope to `< 1e-16`).\n"
                "- **R² is below 0.01 across all 40 schemes** (`max = 0.0028`), so benchmark sensitivity explains "
                "virtually none of daily fund variance. Alpha is therefore excluded from the composite scorecard."
            )
with tab4:
    audit_cols = ["amfi_code_str", "scheme_name", "sharpe_ratio", "supplied_sharpe_ratio", "supplied_sharpe_flag", "cagr_3yr_pct"]
    st.dataframe(
        filtered[audit_cols].round(3).rename(
            columns={
                "amfi_code_str": "AMFI",
                "scheme_name": "Provisional Name",
                "sharpe_ratio": "Validated Sharpe",
                "supplied_sharpe_ratio": "Supplied (Ref Only)",
                "supplied_sharpe_flag": "Audit Flag",
                "cagr_3yr_pct": "3Y CAGR %",
            }
        ),
        width="stretch",
        hide_index=True,
    )

render_section_header("Validated Performance Scorecard", "All metrics sorted by your sidebar ranking control.", tag="Exportable")

score_cols = [
    "amfi_code_str",
    "scheme_name",
    "fund_house",
    "category",
    "cagr_1yr_pct",
    "cagr_3yr_pct",
    "cagr_5yr_pct",
    "sharpe_ratio",
    "sortino_ratio",
    "alpha_annual_pct",
    "beta",
    "r_squared",
    "max_drawdown_pct",
    "fund_score",
    "amfi_audit_status",
]
avail = [c for c in score_cols if c in filtered.columns]
st.dataframe(
    filtered[avail].round(3).rename(
        columns={
            "amfi_code_str": "AMFI",
            "scheme_name": "Provisional Name",
            "fund_house": "Fund House",
            "category": "Category",
            "cagr_1yr_pct": "1Y CAGR %",
            "cagr_3yr_pct": "3Y CAGR %",
            "cagr_5yr_pct": "5Y CAGR (NULL)",
            "sharpe_ratio": "Sharpe (Val.)",
            "sortino_ratio": "Sortino",
            "alpha_annual_pct": "Alpha % (Expl.)",
            "beta": "Beta (Expl.)",
            "r_squared": "R²",
            "max_drawdown_pct": "Max DD %",
            "fund_score": "Score",
            "amfi_audit_status": "AMFI Status",
        }
    ),
    width="stretch",
    hide_index=True,
    height=330,
)

st.download_button(
    label="Download Filtered Performance CSV",
    data=filtered[avail].to_csv(index=False).encode("utf-8"),
    file_name="bluestock_filtered_performance.csv",
    mime="text/csv",
)

render_footer()
