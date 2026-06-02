"""Market & momentum: a 52-week-position gauge + an ownership donut."""
import streamlit as st

import theme as T
from data import metrics as M
from sections import _base as ui

TITLE = "Market & Momentum"
ICON = "\U0001F4CA"  # 📊


def render(data, theme) -> None:
    snap = M.momentum_snapshot(data.info, data.price_now)

    ui.kpi_row([
        ("Beta", ui.ratio(snap["Beta"])),
        ("vs 50D avg", ui.pct(snap["vs 50D avg"]),
         "pos" if (snap["vs 50D avg"] or 0) >= 0 else "neg"),
        ("vs 200D avg", ui.pct(snap["vs 200D avg"]),
         "pos" if (snap["vs 200D avg"] or 0) >= 0 else "neg"),
    ])

    col1, col2 = st.columns(2)

    with col1:
        pos = M.fiftytwo_week_position(data.info, data.price_now)
        if pos is not None:
            g = T.gauge(pos * 100, theme, title="52-week position",
                        vmin=0, vmax=100, suffix="%", height=260)
            st.plotly_chart(g, use_container_width=True)
            lo, hi = snap["52W low"], snap["52W high"]
            if lo is not None and hi is not None:
                ui.note(f"Range: {ui.money(lo, '')} \u2013 {ui.money(hi, '')} {data.currency}")
        else:
            ui.empty_state("52-week range unavailable.")

    with col2:
        own = M.ownership_breakdown(data.info)
        if own:
            fig = T.donut(list(own.keys()), list(own.values()), theme,
                          title="Ownership", height=260,
                          colors=[theme.accent, theme.positive, theme.text_muted])
            st.plotly_chart(fig, use_container_width=True)
        else:
            ui.empty_state("Ownership breakdown unavailable.")
