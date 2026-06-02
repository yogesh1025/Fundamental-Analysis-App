"""Balance sheet & leverage: capital-structure donut + a current-ratio gauge."""
import streamlit as st

import theme as T
from data import metrics as M
from sections import _base as ui

TITLE = "Balance Sheet & Leverage"
ICON = "\U0001F3DB"  # 🏛


def render(data, theme) -> None:
    snap = M.balance_snapshot(data.info, data.balance_annual)
    nd = M.net_debt(data.info, data.balance_annual)
    cover = M.interest_coverage(data.income_annual)

    ui.kpi_row([
        ("Debt / Equity", ui.ratio(snap["Debt / Equity"])),
        ("Quick ratio", ui.ratio(snap["Quick ratio"])),
        ("Net debt", ui.big_money(nd, "")),
        ("Interest coverage", ui.ratio(cover)),
    ])

    col1, col2 = st.columns(2)

    debt, equity = M.capital_structure(data.balance_annual, data.info)
    with col1:
        if debt is not None and equity is not None and (debt + equity) > 0:
            fig = T.donut(["Debt", "Equity"], [max(debt, 0), max(equity, 0)], theme,
                          title="Capital structure", height=260,
                          colors=[theme.negative, theme.accent])
            st.plotly_chart(fig, use_container_width=True)
        else:
            ui.empty_state("Capital structure unavailable.")

    with col2:
        cr = snap["Current ratio"]
        if cr is not None:
            g = T.gauge(cr, theme, title="Current ratio", vmin=0, vmax=3,
                        good_from=1.5, good_to=3, height=260)
            st.plotly_chart(g, use_container_width=True)
        else:
            ui.empty_state("Current ratio unavailable.")
