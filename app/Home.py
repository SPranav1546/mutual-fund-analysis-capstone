"""
Bluestock Mutual Fund Analytics V2.0 — Product Landing Experience
Run from project root: streamlit run app/Home.py
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from utils.charts import bar_aum_by_fund_house, line_sip_trend, scatter_risk_return
from utils.components import (
    init_page,
    render_footer,
    render_global_integrity_notice,
    render_module_card,
    render_primary_kpi,
    render_secondary_kpi_strip,
    render_section_header,
    render_sidebar_shell,
    render_sidebar_status_footer,
)
from utils.data_loader import (
    get_home_metrics,
    load_aum,
    load_db_overview,
    load_latest_successful_etl_run,
    load_performance_bundle,
    load_sip_industry,
)

init_page("Mutual Fund Intelligence")
render_sidebar_shell()
render_sidebar_status_footer()

metrics = get_home_metrics()
db_info = load_db_overview()
last_etl = load_latest_successful_etl_run()

etl_label = (
    f"ETL {last_etl.get('status', 'OK')} · {str(last_etl.get('end_timestamp', '')).replace('T', ' ')[:16]}"
    if last_etl
    else "Snapshot Mode"
)

# A. Signature Hero Section (Home only)
st.markdown(
    f"""
    <div class="bs-home-hero">
        <div class="bs-hero-top">
            <span class="bs-wordmark-inline"><span class="bs-wordmark-bar"></span>BLUESTOCK ANALYTICS</span>
            <span class="bs-fresh-pill"><span class="bs-dot bs-dot-ok"></span>{html.escape(etl_label)}</span>
        </div>
        <h1 class="bs-hero-title">Mutual Fund Intelligence</h1>
        <p class="bs-hero-sub">
            An institutional-style research workspace layered over the validated SQLite warehouse,
            recomputed risk-adjusted performance engine, downside risk diagnostics, and educational fund recommender.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# B. Tiered Market Snapshot (Primary emphasis + compact secondary strip)
k1, k2, k3 = st.columns(3)
with k1:
    render_primary_kpi(
        "10-AMC Sample AUM",
        f"₹{metrics['latest_aum_lakh_cr']:.2f} L Cr",
        f"As of {metrics['latest_aum_date']} · Sample scope only (not full industry)",
        accent="navy",
    )
with k2:
    render_primary_kpi(
        "Latest Monthly SIP Inflow",
        f"₹{metrics['latest_sip_cr']:,.0f} Cr",
        f"{metrics['latest_sip_date']} · Industry monthly series",
        accent="blue",
    )
with k3:
    render_primary_kpi(
        "Total Industry Folios",
        f"{metrics['latest_folios_cr']:.2f} Cr",
        f"{metrics['latest_folio_date']} · 21 irregular observations",
        accent="teal",
    )

audit_summary = " · ".join(f"{v} {k.title()}" for k, v in sorted(metrics["audit_counts"].items())) or "Unavailable"
db_label = f"OK · {db_info['size_mb']:.2f} MB" if db_info["available"] and db_info["integrity"] == "ok" else db_info["integrity"]
render_secondary_kpi_strip(
    [
        ("Fund Houses", f"{metrics['num_amcs']}", "AMCs in sample"),
        ("Schemes Tracked", f"{metrics['num_schemes']}", "Provisional identities"),
        ("NAV Observations", f"{metrics['nav_rows']:,}", "Weekday-only (~4.4 yrs)"),
        ("AMFI Audit", "0 Verified", audit_summary),
        ("SQLite Warehouse", db_label, f"{len(db_info['tables'])} read-only tables"),
    ]
)

# E. Compact Global Data Integrity Strip (concise + expandable full disclosure)
render_global_integrity_notice(
    short_text=(
        "<strong>Data Integrity Status:</strong> "
        f"₹{metrics['latest_aum_lakh_cr']:.2f} L Cr reflects the <strong>{metrics['num_amcs']}-AMC sample</strong> only. "
        "AMFI mapping audit: <strong>33 MISMATCH, 7 REVIEW, 0 VERIFIED</strong> · "
        "weekday-only NAV · synthetic investor records · educational use only."
    ),
    expanded=False,
)

# C. Live Analytics Preview (3 signature charts)
render_section_header(
    "Market & Universe Snapshot",
    "Live previews rendered from the read-only SQLite warehouse and validated CSV layer.",
    tag="Preview",
)

aum_df = load_aum()
sip_df = load_sip_industry()
perf_bundle = load_performance_bundle()

p1, p2 = st.columns([1.05, 1.0])
with p1:
    if not aum_df.empty:
        latest_dt = aum_df["date"].max()
        snap = aum_df[aum_df["date"] == latest_dt]
        st.plotly_chart(bar_aum_by_fund_house(snap, latest_dt.strftime("%Y-%m-%d"), height=330), width="stretch")
with p2:
    if not sip_df.empty:
        st.plotly_chart(line_sip_trend(sip_df, height=330), width="stretch")

if not perf_bundle["sharpe"].empty and not perf_bundle["cagr"].empty:
    rr = perf_bundle["sharpe"][
        ["amfi_code_str", "scheme_name", "fund_house", "category", "annual_volatility_pct", "sharpe_ratio"]
    ].merge(
        perf_bundle["cagr"][["amfi_code_str", "cagr_3yr_pct"]],
        on="amfi_code_str",
        how="left",
    )
    st.plotly_chart(scatter_risk_return(rr, height=345, compact=True), width="stretch")

# D. Platform Research Modules
render_section_header(
    "Research Modules",
    "Select any module from the sidebar navigation to explore institutional-grade views.",
    tag="5 Modules",
)

m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    render_module_card(
        "Module 01",
        "Industry Intelligence",
        "10-AMC sample AUM mix, trajectory, SIP momentum, folio growth, and FY25 category flows.",
        "Open 1_Industry_Overview →",
    )
with m2:
    render_module_card(
        "Module 02",
        "Fund Explorer",
        "Scheme search, AMC/category/risk filters, AMFI verification badges, and NAV history.",
        "Open 2_Fund_Explorer →",
    )
with m3:
    render_module_card(
        "Module 03",
        "Performance Lab",
        "Validated Sharpe (Rf=6.5%), Sortino, CAGR, exploratory CAPM, anomaly audit, and CSV export.",
        "Open 3_Performance_Analytics →",
    )
with m4:
    render_module_card(
        "Module 04",
        "Risk Observatory",
        "Historical 95% VaR/CVaR, rolling 90-obs Sharpe, sector HHI (0–10,000), and risk grades.",
        "Open 4_Risk_Analytics →",
    )
with m5:
    render_module_card(
        "Module 05",
        "Recommendations",
        "Reuses recommender.py directly across Low, Moderate, and High profiles with 9/9 parity.",
        "Open 5_Recommendations →",
    )

# Compact expandable warehouse inventory (keeps Home airy & focused)
with st.expander(f"Inspect SQLite warehouse inventory ({len(db_info['tables'])} read-only tables)", expanded=False):
    if db_info["tables"]:
        tbl_df = pd.DataFrame([{"Table": k, "Row Count": f"{v:,}"} for k, v in db_info["tables"].items()])
        st.dataframe(tbl_df, width="stretch", hide_index=True, height=250)
    else:
        st.info("SQLite database unavailable; app falls back to processed CSVs where possible.")

render_footer()
