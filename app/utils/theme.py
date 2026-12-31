"""
Bluestock Mutual Fund Analytics V2.0 — Design System & Theme Stylesheet
Institutional fintech palette, typography hierarchy, dark navy sidebar shell,
responsive breakpoints, and zero external font/CDN dependencies.
"""

from __future__ import annotations

import streamlit as st

# Official Bluestock V2.0 Palette
DEEP_NAVY = "#101C2C"
MIDNIGHT = "#17283F"
NAVY_SOFT = "#1E3350"
ELECTRIC_BLUE = "#3478F6"
TEAL = "#16B8A6"
BG_SOFT = "#F4F7FB"
WHITE = "#FFFFFF"
BORDER = "#E3E9F2"
BORDER_STRONG = "#CBD5E1"
TEXT_PRIMARY = "#101C2C"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#718096"
POSITIVE = "#159B75"
NEGATIVE = "#D94F5C"
WARNING = "#D99A32"
WARNING_BG = "#FDF8EE"
WARNING_BORDER = "#EAD2A2"


CSS = f"""
<style>
/* ===== Base Typography & App Canvas ===== */
html, body, [class*="css"] {{
    font-family: "Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
    color: {TEXT_PRIMARY};
    -webkit-font-smoothing: antialiased;
}}

.stApp {{
    background-color: {BG_SOFT};
}}

/* Refine top header bar to feel native and minimal */
header[data-testid="stHeader"] {{
    background: rgba(244, 247, 251, 0.85);
    backdrop-filter: blur(8px);
    height: 2.6rem;
    border-bottom: 1px solid rgba(227, 233, 242, 0.6);
}}

.block-container {{
    padding-top: 3.35rem;
    padding-bottom: 2.5rem;
    padding-left: 2.0rem;
    padding-right: 2.0rem;
    max-width: 1400px;
}}

/* Tabular numerals everywhere for institutional readability */
[data-testid="stMetricValue"],
.bs-kpi-p-val,
.bs-kpi-s-val,
.bs-fund-stat-val,
table td {{
    font-variant-numeric: tabular-nums;
}}

/* ===== Institutional Dark Navy Sidebar ===== */
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, {DEEP_NAVY} 0%, {MIDNIGHT} 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.06);
}}

section[data-testid="stSidebar"] > div:first-child {{
    padding-top: 0.75rem;
}}

/* Custom Bluestock CSS wordmark anchored cleanly above native multipage nav */
[data-testid="stSidebarNav"] {{
    padding-top: 0.35rem;
    margin-bottom: 0.35rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding-bottom: 0.85rem;
}}

[data-testid="stSidebarNav"]::before {{
    content: "BLUESTOCK";
    display: block;
    font-size: 1.06rem;
    font-weight: 800;
    letter-spacing: 0.16em;
    color: {WHITE};
    padding: 0.35rem 0.75rem 0.35rem 0.78rem;
    border-left: 3px solid {TEAL};
    margin: 0.35rem 0.75rem 0.85rem 0.85rem;
}}

[data-testid="stSidebarNav"]::after {{
    content: none;
    display: none;
}}

[data-testid="stSidebarNav"] ul {{
    padding: 0 0.65rem;
}}

[data-testid="stSidebarNav"] li a {{
    border-radius: 7px;
    padding: 0.48rem 0.75rem;
    margin: 0.12rem 0;
    transition: background-color 0.15s ease, color 0.15s ease;
    color: #CBD5E1 !important;
    font-size: 0.86rem;
    font-weight: 500;
}}

[data-testid="stSidebarNav"] li a:hover {{
    background-color: rgba(255, 255, 255, 0.07);
    color: {WHITE} !important;
}}

[data-testid="stSidebarNav"] li a[aria-current="page"] {{
    background-color: rgba(52, 120, 246, 0.18);
    color: {WHITE} !important;
    font-weight: 600;
    box-shadow: inset 3px 0 0 {ELECTRIC_BLUE};
}}

[data-testid="stSidebarNav"] li a span {{
    color: inherit !important;
}}

/* Sidebar labels, inputs, captions & buttons */
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] .stMarkdown {{
    color: #E2E8F0;
}}

section[data-testid="stSidebar"] .stCaption,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
    color: #94A3B8 !important;
    font-size: 0.75rem;
}}

section[data-testid="stSidebar"] hr {{
    border-color: rgba(255, 255, 255, 0.1) !important;
    margin: 0.75rem 0 !important;
}}

section[data-testid="stSidebar"] .stButton > button {{
    background-color: rgba(255, 255, 255, 0.08);
    color: {WHITE};
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 7px;
    font-size: 0.80rem;
    font-weight: 600;
    padding: 0.4rem 0.75rem;
    transition: all 0.15s ease;
}}

section[data-testid="stSidebar"] .stButton > button:hover {{
    background-color: {ELECTRIC_BLUE};
    border-color: {ELECTRIC_BLUE};
    color: {WHITE};
}}

section[data-testid="stSidebar"] [data-baseweb="select"] > div,
section[data-testid="stSidebar"] [data-baseweb="input"] > div {{
    background-color: rgba(255, 255, 255, 0.06) !important;
    border-color: rgba(255, 255, 255, 0.14) !important;
    color: {WHITE} !important;
    border-radius: 7px;
}}

section[data-testid="stSidebar"] [data-baseweb="select"] span,
section[data-testid="stSidebar"] [data-baseweb="select"] input,
section[data-testid="stSidebar"] [data-baseweb="input"] input {{
    color: {WHITE} !important;
    font-size: 0.82rem;
}}

/* Restrained Electric-Blue filter pills instead of jarring red default tags */
section[data-testid="stSidebar"] [data-baseweb="tag"] {{
    background-color: rgba(52, 120, 246, 0.28) !important;
    border: 1px solid rgba(52, 120, 246, 0.45) !important;
    color: {WHITE} !important;
    border-radius: 5px !important;
}}
section[data-testid="stSidebar"] [data-baseweb="tag"] span {{
    color: {WHITE} !important;
    font-size: 0.72rem;
}}
section[data-testid="stSidebar"] [data-baseweb="tag"] svg {{
    fill: #CBD5E1 !important;
}}

/* Sidebar radio styling */
section[data-testid="stSidebar"] [role="radiogroup"] label {{
    padding: 0.2rem 0;
    font-size: 0.85rem;
}}

/* Collapse button visible on dark sidebar */
[data-testid="stSidebarCollapseButton"] button {{
    color: #CBD5E1 !important;
}}

/* Sidebar custom status card */
.bs-sb-section {{
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.10em;
    text-transform: uppercase;
    color: #94A3B8;
    margin: 0.65rem 0 0.35rem 0;
}}

.bs-sb-status {{
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 8px;
    padding: 0.65rem 0.78rem;
    font-size: 0.74rem;
    line-height: 1.45;
    color: #CBD5E1;
    margin-bottom: 0.6rem;
}}

.bs-dot {{
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    margin-right: 6px;
    vertical-align: middle;
}}
.bs-dot-ok {{ background: {TEAL}; }}
.bs-dot-warn {{ background: {WARNING}; }}
.bs-dot-err {{ background: {NEGATIVE}; }}

/* ===== Editorial Page Header (Light, Clean, Authoritative) ===== */
.bs-page-hdr {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 1rem;
    padding-bottom: 0.95rem;
    margin-bottom: 1.1rem;
    border-bottom: 1px solid {BORDER};
    flex-wrap: wrap;
}}

.bs-eyebrow {{
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: {ELECTRIC_BLUE};
    margin-bottom: 0.28rem;
}}

.bs-page-title {{
    font-size: 1.65rem;
    font-weight: 750;
    letter-spacing: -0.02em;
    color: {DEEP_NAVY};
    line-height: 1.18;
    margin: 0;
}}

.bs-page-sub {{
    font-size: 0.88rem;
    color: {TEXT_MUTED};
    margin-top: 0.30rem;
    line-height: 1.45;
}}

.bs-hdr-chips {{
    display: flex;
    gap: 0.45rem;
    flex-wrap: wrap;
    align-items: center;
}}

.bs-chip {{
    background: {WHITE};
    border: 1px solid {BORDER};
    color: {TEXT_SECONDARY};
    padding: 0.28rem 0.65rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    white-space: nowrap;
}}
.bs-chip-navy {{
    background: {DEEP_NAVY};
    border-color: {DEEP_NAVY};
    color: {WHITE};
}}
.bs-chip-amber {{
    background: {WARNING_BG};
    border-color: {WARNING_BORDER};
    color: #8A5B0B;
}}
.bs-chip-teal {{
    background: #ECFDF8;
    border-color: #B4E6D6;
    color: #0E6E54;
}}

/* ===== Home Hero (Signature Brand Moment — Used ONLY on Home) ===== */
.bs-home-hero {{
    background: linear-gradient(135deg, {DEEP_NAVY} 0%, {MIDNIGHT} 62%, #19375A 100%);
    border-radius: 14px;
    padding: 1.85rem 2.1rem;
    margin-bottom: 1.2rem;
    color: {WHITE};
    border: 1px solid rgba(255, 255, 255, 0.06);
    position: relative;
    overflow: hidden;
}}

.bs-home-hero::after {{
    content: "";
    position: absolute;
    top: -60px;
    right: -60px;
    width: 260px;
    height: 260px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(22, 184, 166, 0.16) 0%, rgba(52, 120, 246, 0.0) 70%);
    pointer-events: none;
}}

.bs-hero-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 0.75rem;
}}

.bs-wordmark-inline {{
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: #E2E8F0;
    text-transform: uppercase;
}}

.bs-wordmark-bar {{
    display: inline-block;
    width: 14px;
    height: 14px;
    border-radius: 3px;
    background: linear-gradient(135deg, {ELECTRIC_BLUE} 0%, {TEAL} 100%);
}}

.bs-fresh-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 999px;
    padding: 0.24rem 0.7rem;
    font-size: 0.71rem;
    color: #E2E8F0;
    font-weight: 600;
}}

.bs-hero-title {{
    font-size: 2.15rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    line-height: 1.12;
    color: {WHITE};
    margin: 0 0 0.55rem 0;
}}

.bs-hero-sub {{
    font-size: 0.96rem;
    line-height: 1.55;
    color: #CBD5E1;
    max-width: 760px;
    margin: 0;
}}

/* ===== Tiered KPI Components (Not Identical Boxes!) ===== */
.bs-kpi-p {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-top: 3px solid {ELECTRIC_BLUE};
    border-radius: 10px;
    padding: 1.05rem 1.2rem 0.95rem 1.2rem;
    height: 100%;
}}
.bs-kpi-p.navy {{ border-top-color: {DEEP_NAVY}; }}
.bs-kpi-p.teal {{ border-top-color: {TEAL}; }}
.bs-kpi-p.amber {{ border-top-color: {WARNING}; }}
.bs-kpi-p.pos {{ border-top-color: {POSITIVE}; }}
.bs-kpi-p.neg {{ border-top-color: {NEGATIVE}; }}

.bs-kpi-p-lbl {{
    font-size: 0.69rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: {TEXT_MUTED};
}}

.bs-kpi-p-val {{
    font-size: 1.66rem;
    font-weight: 750;
    letter-spacing: -0.02em;
    color: {DEEP_NAVY};
    margin-top: 0.25rem;
    line-height: 1.15;
    white-space: nowrap;
}}

.bs-kpi-p-sub {{
    font-size: 0.76rem;
    color: {TEXT_MUTED};
    margin-top: 0.30rem;
    line-height: 1.35;
}}

.bs-kpi-strip {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 9px;
    padding: 0.72rem 1.05rem;
    margin-top: 0.55rem;
    margin-bottom: 0.75rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}}

.bs-kpi-s-item {{
    min-width: 120px;
    flex: 1 1 120px;
    border-right: 1px solid {BORDER};
    padding-right: 0.9rem;
}}
.bs-kpi-s-item:last-child {{
    border-right: none;
    padding-right: 0;
}}

.bs-kpi-s-lbl {{
    font-size: 0.66rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: {TEXT_MUTED};
}}

.bs-kpi-s-val {{
    font-size: 1.12rem;
    font-weight: 700;
    color: {DEEP_NAVY};
    margin-top: 0.12rem;
}}

.bs-kpi-s-sub {{
    font-size: 0.71rem;
    color: {TEXT_MUTED};
}}

/* ===== Section Headers ===== */
.bs-sec-hdr {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.75rem;
    margin: 1.35rem 0 0.65rem 0;
    padding-bottom: 0.38rem;
    border-bottom: 1px solid {BORDER};
}}

.bs-sec-title {{
    font-size: 1.02rem;
    font-weight: 700;
    color: {DEEP_NAVY};
    letter-spacing: -0.01em;
    margin: 0;
}}

.bs-sec-sub {{
    font-size: 0.78rem;
    color: {TEXT_MUTED};
}}

.bs-sec-tag {{
    font-size: 0.66rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: {TEXT_MUTED};
    background: #EBF0F7;
    padding: 0.16rem 0.5rem;
    border-radius: 4px;
    white-space: nowrap;
}}

/* ===== Compact Global Data Integrity Strip ===== */
.bs-notice {{
    display: flex;
    align-items: center;
    gap: 0.55rem;
    background: {WARNING_BG};
    border: 1px solid {WARNING_BORDER};
    border-left: 3px solid {WARNING};
    border-radius: 7px;
    padding: 0.52rem 0.85rem;
    font-size: 0.78rem;
    color: #7A520A;
    line-height: 1.4;
    margin: 0.35rem 0 0.65rem 0;
}}

.bs-notice strong {{
    color: #5C3D06;
}}

.bs-notice-info {{
    background: #F0F6FE;
    border: 1px solid #CFE0FB;
    border-left: 3px solid {ELECTRIC_BLUE};
    color: #1E3A6E;
}}

/* ===== Module Navigation Cards (Home) ===== */
.bs-mod-card {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 0.95rem 1.05rem;
    height: 100%;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}}
.bs-mod-card:hover {{
    border-color: {ELECTRIC_BLUE};
    box-shadow: 0 4px 14px rgba(16, 28, 44, 0.06);
}}
.bs-mod-code {{
    font-size: 0.64rem;
    font-weight: 700;
    letter-spacing: 0.10em;
    text-transform: uppercase;
    color: {ELECTRIC_BLUE};
}}
.bs-mod-title {{
    font-size: 0.94rem;
    font-weight: 700;
    color: {DEEP_NAVY};
    margin: 0.2rem 0 0.25rem 0;
}}
.bs-mod-desc {{
    font-size: 0.77rem;
    color: {TEXT_MUTED};
    line-height: 1.42;
    margin-bottom: 0.45rem;
}}
.bs-mod-hint {{
    font-size: 0.70rem;
    font-weight: 600;
    color: {TEAL};
}}

/* ===== Scheme Detail Header & Badges ===== */
.bs-badge {{
    display: inline-block;
    padding: 0.18rem 0.56rem;
    border-radius: 999px;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    vertical-align: middle;
}}
.bs-badge-mismatch {{ background: #FDECEF; color: #9F2936; border: 1px solid #F5C2C7; }}
.bs-badge-review {{ background: {WARNING_BG}; color: #8A5B0B; border: 1px solid {WARNING_BORDER}; }}
.bs-badge-verified {{ background: #E9F8F3; color: #0F6E53; border: 1px solid #B6E4D6; }}
.bs-badge-unverified {{ background: #EDF2F7; color: #475569; border: 1px solid #CBD5E1; }}

.bs-scheme-panel {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-left: 4px solid {DEEP_NAVY};
    border-radius: 10px;
    padding: 1.1rem 1.3rem;
    margin: 0.5rem 0 0.9rem 0;
}}
.bs-scheme-code {{
    font-size: 0.70rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: {TEXT_MUTED};
    text-transform: uppercase;
}}
.bs-scheme-name {{
    font-size: 1.24rem;
    font-weight: 750;
    color: {DEEP_NAVY};
    margin: 0.18rem 0 0.65rem 0;
    line-height: 1.25;
}}
.bs-scheme-grid {{
    display: flex;
    flex-wrap: wrap;
    gap: 1.25rem;
    border-top: 1px solid {BORDER};
    padding-top: 0.7rem;
}}
.bs-fund-stat-lbl {{
    font-size: 0.66rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: {TEXT_MUTED};
    font-weight: 600;
}}
.bs-fund-stat-val {{
    font-size: 0.96rem;
    font-weight: 700;
    color: {DEEP_NAVY};
    margin-top: 0.1rem;
}}

/* ===== Recommendation Research Card ===== */
.bs-rec-card {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 1rem 1.15rem;
    height: 100%;
    position: relative;
}}
.bs-rec-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.45rem;
}}
.bs-rec-rank {{
    font-size: 0.68rem;
    font-weight: 700;
    color: {WHITE};
    background: {DEEP_NAVY};
    padding: 0.16rem 0.5rem;
    border-radius: 5px;
    letter-spacing: 0.04em;
}}
.bs-rec-name {{
    font-size: 0.94rem;
    font-weight: 700;
    color: {DEEP_NAVY};
    line-height: 1.3;
    min-height: 2.45rem;
}}
.bs-rec-meta {{
    font-size: 0.74rem;
    color: {TEXT_MUTED};
    margin: 0.18rem 0 0.65rem 0;
}}
.bs-rec-metrics {{
    display: flex;
    justify-content: space-between;
    border-top: 1px solid {BORDER};
    padding-top: 0.58rem;
    gap: 0.5rem;
}}

/* ===== Empty State ===== */
.bs-empty {{
    background: {WHITE};
    border: 1px dashed {BORDER_STRONG};
    border-radius: 10px;
    padding: 1.8rem 1.5rem;
    text-align: center;
    margin: 0.8rem 0;
}}
.bs-empty-title {{
    font-size: 0.98rem;
    font-weight: 700;
    color: {DEEP_NAVY};
}}
.bs-empty-body {{
    font-size: 0.82rem;
    color: {TEXT_MUTED};
    margin-top: 0.25rem;
}}

/* ===== Chart Container Card ===== */
.bs-chart-card {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 0.75rem 0.85rem 0.25rem 0.85rem;
    margin-bottom: 0.75rem;
}}

/* ===== Tabs, Expanders, Dataframes, Buttons ===== */
[data-testid="stTabs"] [role="tablist"] {{
    gap: 1.1rem;
    border-bottom: 1px solid {BORDER};
    margin-bottom: 0.7rem;
}}
[data-testid="stTabs"] [role="tab"] {{
    font-size: 0.84rem;
    font-weight: 600;
    color: {TEXT_MUTED};
    padding: 0.45rem 0.1rem;
}}
[data-testid="stTabs"] [aria-selected="true"] {{
    color: {DEEP_NAVY} !important;
    border-bottom: 2px solid {ELECTRIC_BLUE} !important;
}}

[data-testid="stExpander"] {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 9px;
}}

[data-testid="stExpander"] summary {{
    font-size: 0.83rem;
    font-weight: 600;
    color: {DEEP_NAVY};
}}

.stDownloadButton > button {{
    background: {WHITE};
    color: {DEEP_NAVY};
    border: 1px solid {BORDER_STRONG};
    border-radius: 7px;
    font-size: 0.80rem;
    font-weight: 600;
    padding: 0.42rem 0.9rem;
}}
.stDownloadButton > button:hover {{
    border-color: {ELECTRIC_BLUE};
    color: {ELECTRIC_BLUE};
}}

/* Clean table container */
[data-testid="stDataFrame"] {{
    border: 1px solid {BORDER};
    border-radius: 9px;
    overflow: hidden;
    background: {WHITE};
}}

/* Chart containers: subtle border wrapper on plotly blocks */
[data-testid="stPlotlyChart"] {{
    background: {WHITE};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 0.45rem 0.55rem 0.15rem 0.55rem;
    margin-bottom: 0.55rem;
}}

/* Main content footer */
.bs-footer {{
    margin-top: 1.8rem;
    padding-top: 0.85rem;
    border-top: 1px solid {BORDER};
    font-size: 0.72rem;
    color: {TEXT_MUTED};
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.5rem;
}}

/* ===== Tablet & Narrow Desktop Responsiveness ===== */
@media (max-width: 1024px) {{
    .block-container {{
        padding-left: 1.05rem;
        padding-right: 1.05rem;
        padding-top: 2.2rem;
    }}
    .bs-home-hero {{
        padding: 1.35rem 1.35rem;
    }}
    .bs-hero-title {{
        font-size: 1.62rem;
    }}
    .bs-kpi-p-val {{
        font-size: 1.24rem;
    }}
    .bs-kpi-s-item {{
        border-right: none;
        padding-right: 0;
        flex: 1 1 42%;
    }}
    .bs-page-title {{
        font-size: 1.38rem;
    }}
}}
</style>
"""


def inject_theme() -> None:
    """Inject the Bluestock V2.0 design system CSS into the current Streamlit page."""
    st.markdown(CSS, unsafe_allow_html=True)
