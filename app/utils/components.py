"""
Bluestock Mutual Fund Analytics V2.0 — Reusable UI Components
Shared SaaS shell, editorial headers, tiered KPI displays, compact data-quality
disclosures, badges, research cards, empty states, and footer.
"""

from __future__ import annotations

import html
from typing import Sequence

import streamlit as st

from utils.data_loader import clear_all_caches, load_latest_successful_etl_run
from utils.theme import NEGATIVE, POSITIVE, inject_theme

MANDATORY_WARNINGS: list[tuple[str, str]] = [
    ("AMFI Mapping Audit", "33 MISMATCH, 7 REVIEW, 0 VERIFIED across 40 schemes. Treat AMFI code as primary ID; scheme names are provisional."),
    ("NAV History Pattern", "Weekday-only observations (46,000 rows, Mon-Fri) without exchange-holiday gaps."),
    ("Benchmark R²", "R² is below 0.01 for all 40 schemes (max 0.0028); Alpha/Beta results are exploratory."),
    ("Investor Transactions", "32,778 transactions across 5,000 investors are simulated/synthetic data."),
    ("Portfolio Holdings", "322 equity holdings rows represent a single snapshot dated 2025-12-31."),
    ("Category Inflows", "Covers FY2025 (Apr 2024-Mar 2025) only; no multi-year trend inferred."),
    ("5-Year CAGR", "Unavailable (NULL) for all 40 schemes because history spans ~4.40 years (< 5.0 years)."),
]


def init_page(page_title: str, layout: str = "wide") -> None:
    """Standard page setup and theme injection."""
    st.set_page_config(
        page_title=f"{page_title} | Bluestock Analytics",
        page_icon="◆",
        layout=layout,
        initial_sidebar_state="expanded",
    )
    inject_theme()


def render_sidebar_shell(filter_title: str | None = None) -> None:
    """Consistent dark-navy sidebar footer/status shell placed below native multipage nav."""
    last_etl = load_latest_successful_etl_run()
    with st.sidebar:
        if filter_title:
            st.markdown(f'<div class="bs-sb-section">{html.escape(filter_title)}</div>', unsafe_allow_html=True)


def render_sidebar_status_footer() -> None:
    """Render ETL freshness, data-integrity summary, and manual refresh button at bottom of sidebar."""
    last_etl = load_latest_successful_etl_run()
    with st.sidebar:
        st.divider()
        st.markdown('<div class="bs-sb-section">Data Pipeline Status</div>', unsafe_allow_html=True)
        if last_etl:
            ts = str(last_etl.get("end_timestamp", "N/A")).replace("T", " ")[:16]
            status = str(last_etl.get("status", "UNKNOWN"))
            dot_cls = "bs-dot-ok" if "SUCCESS" in status else "bs-dot-warn"
            st.markdown(
                f'<div class="bs-sb-status">'
                f'<div><span class="bs-dot {dot_cls}"></span><strong>{html.escape(status)}</strong></div>'
                f'<div style="margin-top:3px;">Last ETL: {html.escape(ts)}</div>'
                f'<div>AMFI: 0 verified · 33 mismatch · 7 review</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="bs-sb-status">'
                '<div><span class="bs-dot bs-dot-warn"></span><strong>Snapshot Mode</strong></div>'
                '<div style="margin-top:3px;">No ETL run history logged yet.</div>'
                '</div>',
                unsafe_allow_html=True,
            )

        if st.button("Refresh Cached Data", width="stretch"):
            clear_all_caches()
            st.rerun()
        st.caption("Read-only SQLite · ETL never runs on page load.")


def render_page_header(
    eyebrow: str,
    title: str,
    subtitle: str,
    chips: Sequence[tuple[str, str]] | None = None,
) -> None:
    """Clean editorial page header with optional compact metadata chips."""
    chips_html = ""
    if chips:
        parts = []
        for label, tone in chips:
            cls = f"bs-chip bs-chip-{tone}" if tone in ("navy", "amber", "teal") else "bs-chip"
            parts.append(f'<span class="{cls}">{html.escape(label)}</span>')
        chips_html = f'<div class="bs-hdr-chips">{"".join(parts)}</div>'

    st.markdown(
        f"""
        <div class="bs-page-hdr">
            <div>
                <div class="bs-eyebrow">{html.escape(eyebrow)}</div>
                <h1 class="bs-page-title">{html.escape(title)}</h1>
                <div class="bs-page-sub">{html.escape(subtitle)}</div>
            </div>
            {chips_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str = "", tag: str = "") -> None:
    sub_html = f'<div class="bs-sec-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    tag_html = f'<span class="bs-sec-tag">{html.escape(tag)}</span>' if tag else ""
    st.markdown(
        f"""
        <div class="bs-sec-hdr">
            <div>
                <div class="bs-sec-title">{html.escape(title)}</div>
                {sub_html}
            </div>
            {tag_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_primary_kpi(
    label: str,
    value: str,
    sub: str = "",
    accent: str = "blue",
    value_color: str | None = None,
) -> None:
    cls = f"bs-kpi-p {accent}" if accent in ("navy", "teal", "amber", "pos", "neg") else "bs-kpi-p"
    style_attr = f' style="color:{value_color};"' if value_color else ""
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="bs-kpi-p-lbl">{html.escape(label)}</div>
            <div class="bs-kpi-p-val"{style_attr}>{html.escape(value)}</div>
            <div class="bs-kpi-p-sub">{html.escape(sub)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_secondary_kpi_strip(items: Sequence[tuple[str, str, str]]) -> None:
    """Compact horizontal hairline KPI strip — single-line HTML so Markdown never treats indentation as code."""
    cells = [
        (
            '<div class="bs-kpi-s-item">'
            f'<div class="bs-kpi-s-lbl">{html.escape(label)}</div>'
            f'<div class="bs-kpi-s-val">{html.escape(value)}</div>'
            f'<div class="bs-kpi-s-sub">{html.escape(sub)}</div>'
            "</div>"
        )
        for label, value, sub in items
    ]
    st.markdown(f'<div class="bs-kpi-strip">{"".join(cells)}</div>', unsafe_allow_html=True)


def render_amfi_badge(status: str) -> str:
    norm = str(status or "UNVERIFIED").strip().upper()
    if norm == "VERIFIED":
        return '<span class="bs-badge bs-badge-verified">VERIFIED</span>'
    if norm == "REVIEW":
        return '<span class="bs-badge bs-badge-review">REVIEW</span>'
    if norm == "MISMATCH":
        return '<span class="bs-badge bs-badge-mismatch">MISMATCH</span>'
    return f'<span class="bs-badge bs-badge-unverified">{html.escape(norm)}</span>'


def render_compact_notice(text_html: str, tone: str = "warn") -> None:
    """Sleek single-row contextual notice that preserves disclosures without dominating the page."""
    cls = "bs-notice bs-notice-info" if tone == "info" else "bs-notice"
    st.markdown(f'<div class="{cls}"><div>{text_html}</div></div>', unsafe_allow_html=True)


def render_global_integrity_notice(
    short_text: str = "<strong>Data Scope &amp; Integrity:</strong> 10-AMC sample · AMFI audit: <strong>33 MISMATCH, 7 REVIEW, 0 VERIFIED</strong> · weekday-only NAV · synthetic investor data · educational use only.",
    expanded: bool = False,
) -> None:
    """One restrained global disclosure strip paired with an expandable 7-item detail table."""
    render_compact_notice(short_text, tone="warn")
    with st.expander("View full data-quality & methodological disclosures (7 items)", expanded=expanded):
        for title, detail in MANDATORY_WARNINGS:
            st.markdown(f"- **{title}:** {detail}")
        st.caption(
            "Supplied Liquid-fund Sharpe values (7.68, 6.18, 5.14) are flagged SUSPICIOUS_EQUALS_3Y_RETURN and "
            "excluded from validated rankings. Educational demonstration only — NOT personalised investment advice."
        )


def render_module_card(code: str, title: str, desc: str, hint: str) -> None:
    st.markdown(
        f"""
        <div class="bs-mod-card">
            <div class="bs-mod-code">{html.escape(code)}</div>
            <div class="bs-mod-title">{html.escape(title)}</div>
            <div class="bs-mod-desc">{html.escape(desc)}</div>
            <div class="bs-mod-hint">{html.escape(hint)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_scheme_panel(
    amfi_code: str,
    scheme_name: str,
    status: str,
    stats: Sequence[tuple[str, str]],
) -> None:
    stat_html = "".join(
        f'<div><div class="bs-fund-stat-lbl">{html.escape(k)}</div>'
        f'<div class="bs-fund-stat-val">{html.escape(v)}</div></div>'
        for k, v in stats
    )
    st.markdown(
        f"""
        <div class="bs-scheme-panel">
            <div class="bs-scheme-code">AMFI {html.escape(amfi_code)} &nbsp;·&nbsp; {render_amfi_badge(status)}</div>
            <div class="bs-scheme-name">{html.escape(scheme_name)}</div>
            <div class="bs-scheme-grid">{stat_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_rec_card(
    rank: int,
    amfi_code: str,
    scheme_name: str,
    fund_house: str,
    risk_grade: str,
    sharpe: float,
    cagr_3yr: float,
    max_dd: float,
    audit_status: str,
) -> None:
    sh_color = POSITIVE if sharpe >= 0 else NEGATIVE
    cg_color = POSITIVE if cagr_3yr >= 0 else NEGATIVE
    st.markdown(
        '<div class="bs-rec-card">'
        f'<div class="bs-rec-top"><span class="bs-rec-rank">#{rank} &nbsp;·&nbsp; AMFI {html.escape(amfi_code)}</span>{render_amfi_badge(audit_status)}</div>'
        f'<div class="bs-rec-name">{html.escape(scheme_name)}</div>'
        f'<div class="bs-rec-meta">{html.escape(fund_house)} &nbsp;·&nbsp; {html.escape(risk_grade)}</div>'
        '<div class="bs-rec-metrics">'
        f'<div><div class="bs-fund-stat-lbl">Val. Sharpe</div><div class="bs-fund-stat-val" style="color:{sh_color};">{sharpe:.3f}</div></div>'
        f'<div><div class="bs-fund-stat-lbl">3Y CAGR</div><div class="bs-fund-stat-val" style="color:{cg_color};">{cagr_3yr:.2f}%</div></div>'
        f'<div><div class="bs-fund-stat-lbl">Max DD</div><div class="bs-fund-stat-val" style="color:{NEGATIVE};">{max_dd:.2f}%</div></div>'
        '</div></div>',
        unsafe_allow_html=True,
    )


def render_empty_state(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="bs-empty">
            <div class="bs-empty-title">{html.escape(title)}</div>
            <div class="bs-empty-body">{html.escape(body)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    st.markdown(
        """
        <div class="bs-footer">
            <span><strong>Bluestock Fintech</strong> · Mutual Fund Analytics Capstone V2.0 (Educational Demonstration)</span>
            <span>Not personalised investment advice · All fund-specific metrics provisional pending AMFI verification</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
