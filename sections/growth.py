"""Growth: revenue and EPS trajectory + CAGR / YoY snapshot."""
import plotly.graph_objects as go
import streamlit as st

import theme as T
from data import metrics as M
from sections import _base as ui

TITLE = "Growth"
ICON = "\U0001F4C8"  # 📈


def render(data, theme) -> None:
    snap = M.growth_snapshot(data.income_annual, years=5)

    ui.kpi_row([
        ("Revenue CAGR (5Y)", ui.pct(snap["Revenue CAGR"]),
         "pos" if (snap["Revenue CAGR"] or 0) > 0 else "neg"),
        ("EPS CAGR (5Y)", ui.pct(snap["EPS CAGR"]),
         "pos" if (snap["EPS CAGR"] or 0) > 0 else "neg"),
        ("Revenue YoY", ui.pct(snap["Revenue YoY"])),
        ("EPS YoY", ui.pct(snap["EPS YoY"])),
    ])

    rev = M.revenue_by_year(data.income_annual, years=5)
    if not rev.empty:
        fig = go.Figure(go.Bar(
            x=[str(y) for y in rev.index], y=rev.values,
            marker_color=theme.accent,
            hovertemplate="%{x}: %{y:.3s}<extra></extra>",
        ))
        fig.update_layout(title=f"Revenue by year ({data.currency})")
        T.style_fig(fig, theme, height=280)
        fig.update_yaxes(tickformat="~s")
        st.plotly_chart(fig, use_container_width=True)
    else:
        ui.empty_state("Revenue history unavailable for this ticker.")

    eps = M.annual_eps(data.income_annual, years=5)
    if not eps.empty:
        fig2 = go.Figure(go.Bar(
            x=[str(y) for y in eps.index], y=eps.values,
            marker_color=[theme.positive if v >= 0 else theme.negative for v in eps.values],
            hovertemplate="%{x}: %{y:.2f}<extra></extra>",
        ))
        fig2.update_layout(title=f"Diluted EPS by year ({data.currency})")
        T.style_fig(fig2, theme, height=260)
        st.plotly_chart(fig2, use_container_width=True)
