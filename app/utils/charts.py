"""
Bluestock Mutual Fund Analytics V2.0 — Institutional Plotly Chart System
Restrained fintech palette, subtle gridlines, crisp hover templates,
consistent spacing, and zero changes to underlying analytical calculations.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.theme import (
    DEEP_NAVY,
    ELECTRIC_BLUE,
    MIDNIGHT,
    NEGATIVE,
    POSITIVE,
    TEAL,
    TEXT_MUTED,
    WARNING,
)

# Restrained institutional categorical palette
CATEGORY_PALETTE = [
    ELECTRIC_BLUE,
    TEAL,
    DEEP_NAVY,
    "#64748B",
    WARNING,
    "#5B8DEF",
    "#0F766E",
    "#475569",
]

FONT_FAMILY = "Inter, Segoe UI, -apple-system, BlinkMacSystemFont, Roboto, sans-serif"


def _style_fig(
    fig: go.Figure,
    title: str,
    subtitle: str = "",
    height: int = 360,
    yaxis_title: str = "",
    xaxis_title: str = "",
    hovermode: str = "x unified",
) -> go.Figure:
    title_html = (
        f"<b style='color:{DEEP_NAVY};font-size:13.5px'>{title}</b>"
        + (f"<br><span style='color:{TEXT_MUTED};font-size:11px'>{subtitle}</span>" if subtitle else "")
    )
    fig.update_layout(
        title=dict(text=title_html, x=0.015, y=0.955, xanchor="left", yanchor="top"),
        height=height,
        margin=dict(l=16, r=18, t=58 if subtitle else 44, b=62),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family=FONT_FAMILY, color=DEEP_NAVY, size=11.5),
        hoverlabel=dict(
            bgcolor=DEEP_NAVY,
            bordercolor=MIDNIGHT,
            font=dict(family=FONT_FAMILY, color="#FFFFFF", size=11.5),
        ),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.20,
            xanchor="center",
            x=0.5,
            font=dict(size=10.5, color=TEXT_MUTED),
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(
            title=dict(text=xaxis_title, font=dict(size=10.5, color=TEXT_MUTED)),
            showgrid=False,
            linecolor="#CBD5E1",
            linewidth=1,
            tickfont=dict(size=10.5, color=TEXT_MUTED),
            zeroline=False,
        ),
        yaxis=dict(
            title=dict(text=yaxis_title, font=dict(size=10.5, color=TEXT_MUTED)),
            gridcolor="#EDF2F7",
            gridwidth=1,
            showline=False,
            tickfont=dict(size=10.5, color=TEXT_MUTED),
            zerolinecolor="#CBD5E1",
            zerolinewidth=1,
        ),
        hovermode=hovermode,
    )
    return fig


def bar_aum_by_fund_house(df: pd.DataFrame, selected_date_label: str, height: int = 385) -> go.Figure:
    ordered = df.sort_values("aum_lakh_crore", ascending=True).copy()
    max_val = float(ordered["aum_lakh_crore"].max()) if not ordered.empty else 1.0
    colors = [ELECTRIC_BLUE if i == len(ordered) - 1 else MIDNIGHT for i in range(len(ordered))]
    # Highlight top AMC in Electric Blue, rest in refined slate-blue gradient
    if len(ordered) > 1:
        colors = [
            ELECTRIC_BLUE if i == len(ordered) - 1 else ("#2A4A72" if i >= len(ordered) - 3 else "#94A3B8")
            for i in range(len(ordered))
        ]
    fig = go.Figure(
        go.Bar(
            x=ordered["aum_lakh_crore"],
            y=ordered["fund_house"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=ordered["aum_lakh_crore"].map(lambda v: f"₹{v:.2f} L Cr"),
            textposition="outside",
            textfont=dict(size=10.5, color=DEEP_NAVY),
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>Sample AUM: ₹%{x:.2f} L Cr<extra></extra>",
        )
    )
    fig = _style_fig(
        fig,
        "10-AMC Sample AUM Composition",
        f"Reporting date: {selected_date_label} · Not total Indian MF industry AUM",
        height=height,
        xaxis_title="AUM (₹ Lakh Crore)",
        hovermode="y",
    )
    fig.update_xaxes(range=[0, max_val * 1.24], showgrid=True, gridcolor="#EDF2F7")
    fig.update_yaxes(showgrid=False)
    return fig


def line_aum_trend(df: pd.DataFrame, height: int = 385) -> go.Figure:
    agg = df.groupby("date", as_index=False)["aum_lakh_crore"].sum().sort_values("date")
    first_v = float(agg["aum_lakh_crore"].iloc[0]) if not agg.empty else 0.0
    last_v = float(agg["aum_lakh_crore"].iloc[-1]) if not agg.empty else 0.0
    delta_pct = ((last_v - first_v) / first_v * 100.0) if first_v > 0 else 0.0

    fig = go.Figure(
        go.Scatter(
            x=agg["date"],
            y=agg["aum_lakh_crore"],
            mode="lines+markers",
            name="10-AMC Sample",
            line=dict(color=DEEP_NAVY, width=2.4),
            marker=dict(size=7, color=ELECTRIC_BLUE, line=dict(color="#FFFFFF", width=1.5)),
            fill="tozeroy",
            fillcolor="rgba(52, 120, 246, 0.07)",
            hovertemplate="<b>%{x|%b %Y}</b><br>Sample AUM: ₹%{y:.2f} L Cr<extra></extra>",
        )
    )
    if not agg.empty:
        fig.add_annotation(
            x=agg["date"].iloc[-1],
            y=last_v,
            text=f"₹{last_v:.2f} L Cr ({delta_pct:+.1f}%)",
            showarrow=True,
            arrowhead=0,
            ax=-48,
            ay=-24,
            font=dict(size=10.5, color=DEEP_NAVY, family=FONT_FAMILY),
            bgcolor="#FFFFFF",
            bordercolor="#E3E9F2",
            borderwidth=1,
            borderpad=3,
        )
    return _style_fig(
        fig,
        "Sample AUM Trajectory",
        "Sum across selected AMCs at each reporting date",
        height=height,
        yaxis_title="₹ Lakh Crore",
    )


def line_sip_trend(df: pd.DataFrame, height: int = 355) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["month"],
            y=df["sip_inflow_crore"],
            name="Monthly SIP Inflow (₹ Cr)",
            marker=dict(color=ELECTRIC_BLUE, opacity=0.82),
            hovertemplate="<b>%{x|%b %Y}</b><br>SIP Inflow: ₹%{y:,.0f} Cr<extra></extra>",
        )
    )
    if "active_sip_accounts_crore" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["month"],
                y=df["active_sip_accounts_crore"],
                name="Active Accounts (Cr)",
                yaxis="y2",
                mode="lines",
                line=dict(color=TEAL, width=2.3),
                hovertemplate="Active Accounts: %{y:.2f} Cr<extra></extra>",
            )
        )
    fig = _style_fig(
        fig,
        "SIP Inflow Momentum & Active Accounts",
        "Jan 2022 – Dec 2025 industry monthly series",
        height=height,
        yaxis_title="Inflow (₹ Crore)",
    )
    fig.update_layout(
        yaxis2=dict(
            title=dict(text="Accounts (Cr)", font=dict(size=10.5, color=TEAL)),
            overlaying="y",
            side="right",
            showgrid=False,
            tickfont=dict(size=10.5, color=TEAL),
        )
    )
    return fig


def line_folio_growth(df: pd.DataFrame, height: int = 355) -> go.Figure:
    fig = go.Figure()
    series = [
        ("total_folios_crore", "Total", DEEP_NAVY, 2.5),
        ("equity_folios_crore", "Equity", ELECTRIC_BLUE, 2.0),
        ("hybrid_folios_crore", "Hybrid", TEAL, 1.8),
        ("debt_folios_crore", "Debt", WARNING, 1.6),
    ]
    for col, label, color, width in series:
        if col in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["month"],
                    y=df[col],
                    mode="lines+markers",
                    name=label,
                    line=dict(color=color, width=width),
                    marker=dict(size=4.5),
                    hovertemplate=f"{label}: %{{y:.2f}} Cr<extra></extra>",
                )
            )
    return _style_fig(
        fig,
        "Industry Folio Expansion",
        "21 irregularly spaced reporting points · No interpolation",
        height=height,
        yaxis_title="Folios (Crore)",
    )


def bar_category_inflows(df: pd.DataFrame, height: int = 395) -> go.Figure:
    agg = df.groupby("category", as_index=False)["net_inflow_crore"].sum().sort_values("net_inflow_crore", ascending=True)
    colors = [POSITIVE if v >= 0 else NEGATIVE for v in agg["net_inflow_crore"]]
    max_abs = float(agg["net_inflow_crore"].abs().max()) if not agg.empty else 1.0
    min_val = float(agg["net_inflow_crore"].min()) if not agg.empty else 0.0
    fig = go.Figure(
        go.Bar(
            x=agg["net_inflow_crore"],
            y=agg["category"],
            orientation="h",
            marker=dict(color=colors, opacity=0.9),
            text=agg["net_inflow_crore"].map(lambda v: f"₹{v:,.0f} Cr"),
            textposition="outside",
            textfont=dict(size=10, color=DEEP_NAVY),
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>FY25 Net Inflow: ₹%{x:,.0f} Cr<extra></extra>",
        )
    )
    fig.add_vline(x=0, line_color="#94A3B8", line_width=1)
    fig = _style_fig(
        fig,
        "FY2025 Net Category Inflows",
        "Apr 2024 – Mar 2025 only · Positive (green) vs outflow (red)",
        height=height,
        xaxis_title="Net Inflow (₹ Crore)",
        hovermode="y",
    )
    left_pad = min_val * 1.25 if min_val < 0 else -max_abs * 0.02
    fig.update_xaxes(range=[left_pad, max_abs * 1.25], showgrid=True, gridcolor="#EDF2F7")
    fig.update_yaxes(showgrid=False)
    return fig


def line_nav_history(df: pd.DataFrame, scheme_label: str, height: int = 355) -> go.Figure:
    start_nav = float(df["nav"].iloc[0]) if not df.empty else 0.0
    end_nav = float(df["nav"].iloc[-1]) if not df.empty else 0.0
    chg_pct = ((end_nav - start_nav) / start_nav * 100.0) if start_nav > 0 else 0.0
    line_col = POSITIVE if chg_pct >= 0 else NEGATIVE
    fill_col = "rgba(21, 155, 117, 0.08)" if chg_pct >= 0 else "rgba(217, 79, 92, 0.08)"

    fig = go.Figure(
        go.Scatter(
            x=df["date"],
            y=df["nav"],
            mode="lines",
            name="NAV (₹)",
            line=dict(color=line_col, width=2.0),
            fill="tozeroy",
            fillcolor=fill_col,
            hovertemplate="<b>%{x|%d %b %Y}</b><br>NAV: ₹%{y:.2f}<extra></extra>",
        )
    )
    return _style_fig(
        fig,
        f"Provisional NAV History — {scheme_label}",
        f"Weekday-only series · Period change: {chg_pct:+.1f}% (₹{start_nav:.2f} → ₹{end_nav:.2f})",
        height=height,
        yaxis_title="NAV (₹)",
    )


def scatter_risk_return(df: pd.DataFrame, height: int = 415, compact: bool = False) -> go.Figure:
    plot_df = df.dropna(subset=["annual_volatility_pct", "cagr_3yr_pct"]).copy()
    fig = px.scatter(
        plot_df,
        x="annual_volatility_pct",
        y="cagr_3yr_pct",
        color="category",
        size=plot_df["sharpe_ratio"].clip(lower=0.08) if "sharpe_ratio" in plot_df.columns else None,
        size_max=22 if not compact else 18,
        hover_data={
            "amfi_code_str": True,
            "scheme_name": True,
            "fund_house": True,
            "sharpe_ratio": ":.3f",
            "annual_volatility_pct": ":.2f",
            "cagr_3yr_pct": ":.2f",
        },
        color_discrete_sequence=CATEGORY_PALETTE,
    )
    fig.update_traces(marker=dict(line=dict(width=1, color="#FFFFFF"), opacity=0.88))
    if not plot_df.empty:
        fig.add_hline(
            y=float(plot_df["cagr_3yr_pct"].median()),
            line_dash="dot",
            line_color="#CBD5E1",
            annotation_text="Median 3Y CAGR",
            annotation_font=dict(size=9.5, color=TEXT_MUTED),
            annotation_position="bottom right",
        )
    subtitle = "Bubble size = Validated Sharpe (Rf=6.5%) · Provisional mappings"
    fig = _style_fig(
        fig,
        "Risk vs. 3-Year Return" if not compact else "Risk–Return Universe (40 Schemes)",
        subtitle,
        height=height,
        xaxis_title="Annualised Volatility (%)",
        yaxis_title="3-Year CAGR (%)",
        hovermode="closest",
    )
    fig.update_layout(
        legend_title_text="",
        margin=dict(l=16, r=18, t=58, b=76),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.26,
            xanchor="center",
            x=0.5,
            font=dict(size=10.5, color=TEXT_MUTED),
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EDF2F7")
    return fig


def bar_metric_comparison(df: pd.DataFrame, metric_col: str, title: str, subtitle: str, yaxis_title: str, height: int = 395) -> go.Figure:
    ordered = df.dropna(subset=[metric_col]).sort_values(metric_col, ascending=False).head(12).copy()
    labels = ordered["amfi_code_str"] + " · " + ordered["scheme_name"].astype(str).str.slice(0, 22)
    colors = [POSITIVE if v >= 0 else NEGATIVE for v in ordered[metric_col]]
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=ordered[metric_col],
            marker=dict(color=colors, opacity=0.9),
            text=ordered[metric_col].map(lambda v: f"{v:.3f}"),
            textposition="outside",
            textfont=dict(size=9.5, color=DEEP_NAVY),
            hovertemplate="<b>%{x}</b><br>" + yaxis_title + ": %{y:.3f}<extra></extra>",
        )
    )
    fig.add_hline(y=0, line_color="#94A3B8", line_width=1)
    fig = _style_fig(fig, title, subtitle, height=height, yaxis_title=yaxis_title, hovermode="x")
    fig.update_xaxes(tickangle=-32, tickfont=dict(size=9.5, color=TEXT_MUTED))
    return fig


def line_rolling_sharpe(df: pd.DataFrame, amfi_code_str: str, height: int = 345) -> go.Figure:
    mean_rs = float(df["rolling_sharpe_90d"].mean()) if not df.empty else 0.0
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["rolling_sharpe_90d"],
            mode="lines",
            name="Rolling 90-Obs Sharpe",
            line=dict(color=ELECTRIC_BLUE, width=1.8),
            fill="tozeroy",
            fillcolor="rgba(52, 120, 246, 0.06)",
            hovertemplate="<b>%{x|%d %b %Y}</b><br>Rolling Sharpe: %{y:.3f}<extra></extra>",
        )
    )
    fig.add_hline(y=0, line_dash="solid", line_color="#94A3B8", line_width=1)
    fig.add_hline(
        y=mean_rs,
        line_dash="dot",
        line_color=TEAL,
        annotation_text=f"Mean {mean_rs:.2f}",
        annotation_font=dict(size=10, color=TEAL),
    )
    return _style_fig(
        fig,
        f"Rolling 90-Observation Sharpe — AMFI {amfi_code_str}",
        "Rf = 6.5% p.a. compounded daily · min_periods=90 · zero-std guarded",
        height=height,
        yaxis_title="Annualised Sharpe",
    )


def bar_var_cvar(df: pd.DataFrame, top_n: int = 15, height: int = 385) -> go.Figure:
    ordered = df.sort_values("cvar_95_loss_pct", ascending=False).head(top_n)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=ordered["amfi_code_str"],
            y=ordered["var_95_loss_pct"],
            name="95% VaR Loss (%)",
            marker=dict(color=WARNING, opacity=0.9),
            hovertemplate="AMFI %{x}<br>VaR 95% Loss: %{y:.2f}%<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=ordered["amfi_code_str"],
            y=ordered["cvar_95_loss_pct"],
            name="95% CVaR Loss (%)",
            marker=dict(color=NEGATIVE, opacity=0.92),
            hovertemplate="AMFI %{x}<br>CVaR 95% Loss: %{y:.2f}%<extra></extra>",
        )
    )
    fig = _style_fig(
        fig,
        f"Tail Downside Risk — Top {top_n} by 95% VaR & CVaR",
        "Positive daily loss % · Weekday-only NAV series",
        height=height,
        yaxis_title="Daily Loss (%)",
    )
    fig.update_layout(barmode="group", bargap=0.22, bargroupgap=0.08)
    fig.update_xaxes(type="category", tickangle=-35, tickfont=dict(size=9.5, color=TEXT_MUTED))
    return fig


def bar_hhi(df: pd.DataFrame, top_n: int = 15, height: int = 385) -> go.Figure:
    ordered = df.sort_values("hhi", ascending=False).head(top_n)
    colors = [
        NEGATIVE if v >= 2500 else (WARNING if v >= 1500 else POSITIVE)
        for v in ordered["hhi"]
    ]
    fig = go.Figure(
        go.Bar(
            x=ordered["amfi_code_str"],
            y=ordered["hhi"],
            marker=dict(color=colors, opacity=0.9),
            text=ordered["hhi"].map(lambda v: f"{v:,.0f}"),
            textposition="outside",
            textfont=dict(size=9.2, color=DEEP_NAVY),
            hovertemplate="AMFI %{x}<br>Sector HHI: %{y:,.2f} / 10,000<extra></extra>",
        )
    )
    fig.add_hline(
        y=2500,
        line_dash="dash",
        line_color=NEGATIVE,
        line_width=1.1,
        annotation_text="High (2,500)",
        annotation_font=dict(size=9.5, color=NEGATIVE),
    )
    fig.add_hline(
        y=1500,
        line_dash="dot",
        line_color=WARNING,
        line_width=1.1,
        annotation_text="Moderate (1,500)",
        annotation_font=dict(size=9.5, color=WARNING),
    )
    fig = _style_fig(
        fig,
        f"Sector Concentration (HHI) — Top {top_n} Equity Schemes",
        "0–10,000 percentage-squared scale · Holdings snapshot 2025-12-31",
        height=height,
        yaxis_title="Sector HHI",
        hovermode="x",
    )
    fig.update_xaxes(type="category", tickangle=-35, tickfont=dict(size=9.5, color=TEXT_MUTED))
    return fig


def bar_risk_grade_dist(df: pd.DataFrame, height: int = 295) -> go.Figure:
    rg = df["risk_grade"].value_counts().reset_index()
    rg.columns = ["Risk Grade", "Count"]
    tone_map = {
        "Low": POSITIVE,
        "Moderate": ELECTRIC_BLUE,
        "Moderately High": WARNING,
        "High": "#E07A3A",
        "Very High": NEGATIVE,
    }
    colors = [tone_map.get(g, "#64748B") for g in rg["Risk Grade"]]
    fig = go.Figure(
        go.Bar(
            x=rg["Risk Grade"],
            y=rg["Count"],
            marker=dict(color=colors, opacity=0.92),
            text=rg["Count"],
            textposition="outside",
            textfont=dict(size=10.5, color=DEEP_NAVY),
            hovertemplate="<b>%{x}</b><br>Schemes: %{y}<extra></extra>",
        )
    )
    return _style_fig(
        fig,
        "Scheme Distribution by Risk Grade",
        "Supplied classification across 40 schemes",
        height=height,
        yaxis_title="Schemes",
        hovermode="x",
    )


def bar_alpha_beta_scatter(df: pd.DataFrame, height: int = 365) -> go.Figure:
    plot_df = df.dropna(subset=["beta", "alpha_annual_pct"]).copy()
    fig = go.Figure(
        go.Scatter(
            x=plot_df["beta"],
            y=plot_df["alpha_annual_pct"],
            mode="markers",
            marker=dict(
                size=10,
                color=[POSITIVE if v >= 0 else NEGATIVE for v in plot_df["alpha_annual_pct"]],
                opacity=0.85,
                line=dict(width=1, color="#FFFFFF"),
            ),
            text=plot_df["amfi_code_str"] + " · " + plot_df["scheme_name"].astype(str).str.slice(0, 26),
            customdata=plot_df[["r_squared", "benchmark_used"]].values,
            hovertemplate=(
                "<b>%{text}</b><br>Beta: %{x:.3f}<br>Alpha: %{y:.2f}%"
                "<br>R²: %{customdata[0]:.4f}<br>Benchmark: %{customdata[1]}<extra></extra>"
            ),
        )
    )
    fig.add_hline(y=0, line_color="#94A3B8", line_width=1, line_dash="dot")
    fig.add_vline(x=0, line_color="#94A3B8", line_width=1, line_dash="dot")
    fig = _style_fig(
        fig,
        "Exploratory CAPM Alpha vs. Beta",
        "All 40 schemes have R² < 0.01 (max 0.0028) — interpret with caution",
        height=height,
        xaxis_title="Beta (vs. Category Benchmark)",
        yaxis_title="Annualised Alpha (%)",
        hovermode="closest",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EDF2F7")
    return fig
