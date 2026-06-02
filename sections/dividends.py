"""
Dividends — the first full section, and the pattern every other section follows:

    1. pull raw frames off `data`
    2. compute via data.metrics (pure functions)
    3. render KPIs + its own charts, owning its own layout/heights
    4. read colours from `theme`, never style globally
"""
import plotly.graph_objects as go
import streamlit as st

import theme as T
from data import metrics as M
from sections import _base as ui

TITLE = "Dividends"
ICON = "\U0001F4B8"  # 💸


def render(data, theme) -> None:
    div = data.dividends
    if div is None or len(div) == 0:
        ui.empty_state(f"{data.ticker} currently pays no dividend.")
        return

    # --- metrics --------------------------------------------------------------
    yld = M.dividend_yield(div, data.price_now)
    payout = M.payout_ratio(div, data.income_annual, years=5)
    cagr = M.dividend_cagr(div, years=5)
    cov = M.coverage_latest(div, data.income_annual)
    latest_payout = float(payout.iloc[-1]) if not payout.empty else None

    # --- KPIs -----------------------------------------------------------------
    ui.kpi_row([
        ("Dividend yield", ui.pct(yld)),
        ("Payout ratio (latest)", ui.pct(latest_payout)),
        ("5Y dividend CAGR", ui.pct(cagr), "pos" if (cagr or 0) > 0 else "neg"),
        ("Coverage", ui.ratio(cov)),
    ])

    # --- Payout ratio by year (the chart you originally asked for) ------------
    if not payout.empty:
        years = [str(y) for y in payout.index]
        vals = payout.values * 100
        fig = go.Figure(go.Bar(
            x=years, y=vals,
            marker_color=theme.accent,
            text=[f"{v:.0f}%" for v in vals],
            textposition="outside",
            textfont=dict(color=theme.text_muted),
            hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
        ))
        fig.update_layout(title="Payout ratio by year")
        T.style_fig(fig, theme, height=300)
        # rule-of-thumb "comfortable payout" reference line at 60%
        fig.add_hline(y=60, line_dash="dot", line_color=theme.text_muted, opacity=0.45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        ui.empty_state("Not enough overlapping dividend + earnings history to compute payout ratio.")

    # --- Dividend per share by year ------------------------------------------
    dps = M.annual_dividends(div, years=5)
    if not dps.empty:
        fig2 = go.Figure(go.Bar(
            x=[str(y) for y in dps.index], y=dps.values,
            marker_color=theme.accent,
            hovertemplate="%{x}: %{y:.2f}<extra></extra>",
        ))
        fig2.update_layout(title=f"Dividend per share ({data.currency})")
        T.style_fig(fig2, theme, height=260)
        st.plotly_chart(fig2, use_container_width=True)
