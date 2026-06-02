"""Profitability & returns: margin trend (grouped bars) + an ROE gauge."""
import plotly.graph_objects as go
import streamlit as st

import theme as T
from data import metrics as M
from sections import _base as ui

TITLE = "Profitability & Returns"
ICON = "\U0001F4B0"  # 💰


def render(data, theme) -> None:
    snap = M.returns_snapshot(data.info)

    ui.kpi_row([
        ("ROE", ui.pct(snap["ROE"])),
        ("ROA", ui.pct(snap["ROA"])),
        ("Net margin", ui.pct(snap["Net margin"])),
        ("Gross margin", ui.pct(snap["Gross margin"])),
    ])

    m = M.margins_by_year(data.income_annual, years=5)
    series = [(c, theme.accent if c == "Gross" else (theme.text_muted if c == "Operating" else theme.positive))
              for c in ("Gross", "Operating", "Net") if c in m.columns and m[c].notna().any()]
    if series:
        years = [str(y) for y in m.index]
        fig = go.Figure()
        for name, color in series:
            fig.add_bar(name=name, x=years, y=(m[name] * 100).values,
                        marker_color=color,
                        hovertemplate=name + ": %{y:.1f}%<extra></extra>")
        fig.update_layout(title="Margins by year", barmode="group")
        T.style_fig(fig, theme, height=320)
        fig.update_layout(showlegend=True)
        fig.update_yaxes(ticksuffix="%")
        st.plotly_chart(fig, use_container_width=True)
    else:
        ui.empty_state("Margin history unavailable for this ticker.")

    roe = snap["ROE"]
    if roe is not None:
        g = T.gauge(roe * 100, theme, title="Return on equity",
                    vmin=0, vmax=40, suffix="%", good_from=15, good_to=40, height=240)
        st.plotly_chart(g, use_container_width=True)
