"""Cash flow: operating CF vs capex (grouped) + free cash flow by year."""
import plotly.graph_objects as go
import streamlit as st

import theme as T
from data import metrics as M
from sections import _base as ui

TITLE = "Cash Flow"
ICON = "\U0001F4B5"  # 💵


def render(data, theme) -> None:
    snap = M.fcf_snapshot(data.info, data.cashflow_annual)

    ui.kpi_row([
        ("Free cash flow", ui.big_money(snap["Free cash flow"], "")),
        ("FCF yield", ui.pct(snap["FCF yield"])),
        ("FCF margin", ui.pct(snap["FCF margin"])),
    ])

    cf = M.cashflow_by_year(data.cashflow_annual, years=5)
    if cf.empty:
        ui.empty_state("Cash-flow history unavailable for this ticker.")
        return

    years = [str(y) for y in cf.index]

    if "Operating CF" in cf.columns or "CapEx" in cf.columns:
        fig = go.Figure()
        if "Operating CF" in cf.columns:
            fig.add_bar(name="Operating CF", x=years, y=cf["Operating CF"].values,
                        marker_color=theme.accent, hovertemplate="Operating CF: %{y:.3s}<extra></extra>")
        if "CapEx" in cf.columns:
            fig.add_bar(name="CapEx", x=years, y=cf["CapEx"].values,
                        marker_color=theme.text_muted, hovertemplate="CapEx: %{y:.3s}<extra></extra>")
        fig.update_layout(title=f"Operating cash flow vs capex ({data.currency})", barmode="group")
        T.style_fig(fig, theme, height=300)
        fig.update_layout(showlegend=True)
        fig.update_yaxes(tickformat="~s")
        st.plotly_chart(fig, use_container_width=True)

    if "Free CF" in cf.columns:
        fcf = cf["Free CF"]
        fig2 = go.Figure(go.Bar(
            x=years, y=fcf.values,
            marker_color=[theme.positive if v >= 0 else theme.negative for v in fcf.values],
            hovertemplate="%{x}: %{y:.3s}<extra></extra>",
        ))
        fig2.update_layout(title=f"Free cash flow by year ({data.currency})")
        T.style_fig(fig2, theme, height=260)
        fig2.update_yaxes(tickformat="~s")
        st.plotly_chart(fig2, use_container_width=True)
