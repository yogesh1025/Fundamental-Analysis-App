"""Valuation: current multiples + market value over the last 5 years."""
import plotly.graph_objects as go
import streamlit as st

import theme as T
from data import metrics as M
from sections import _base as ui

TITLE = "Valuation"
ICON = "\U0001F4CF"  # 📏


def render(data, theme) -> None:
    mult = M.valuation_multiples(data.info)

    ui.kpi_row([
        ("P/E (TTM)", ui.ratio(mult["P/E (TTM)"])),
        ("Forward P/E", ui.ratio(mult["Forward P/E"])),
        ("P/B", ui.ratio(mult["P/B"])),
        ("EV/EBITDA", ui.ratio(mult["EV/EBITDA"])),
    ])

    mcap = M.market_cap_by_year(data.price, data.shares, data.info, years=5)
    if not mcap.empty:
        fig = go.Figure(go.Bar(
            x=[str(y) for y in mcap.index], y=mcap.values,
            marker_color=theme.accent,
            text=[ui.big_money(v, "") for v in mcap.values],
            textposition="outside", textfont=dict(color=theme.text_muted),
            hovertemplate="%{x}: %{text}<extra></extra>",
        ))
        fig.update_layout(title=f"Market value by year ({data.currency})")
        T.style_fig(fig, theme, height=300)
        fig.update_yaxes(tickformat="~s")
        st.plotly_chart(fig, use_container_width=True)
    else:
        ui.empty_state("Market-value history unavailable for this ticker.")

    pairs = [(k, v) for k, v in mult.items() if v is not None and v > 0]
    if pairs:
        labels = [k for k, _ in pairs]
        vals = [v for _, v in pairs]
        fig2 = go.Figure(go.Bar(
            x=vals, y=labels, orientation="h",
            marker_color=theme.accent,
            text=[f"{v:.1f}\u00d7" for v in vals], textposition="outside",
            textfont=dict(color=theme.text_muted),
            hovertemplate="%{y}: %{x:.2f}\u00d7<extra></extra>",
        ))
        fig2.update_layout(title="Valuation multiples")
        T.style_fig(fig2, theme, height=max(180, 40 * len(pairs) + 80))
        fig2.update_yaxes(autorange="reversed")
        st.plotly_chart(fig2, use_container_width=True)
