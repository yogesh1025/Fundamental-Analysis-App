"""
Shared section helpers + the Section render wrapper. No data fetching here.

The section contract: each sections/<name>.py module exposes
    TITLE : str
    ICON  : str
    render(data, theme) -> None
app.py loops a registry (dev.py / stable.py) and calls render_section() on each.
"""
import pandas as pd
import streamlit as st


# --- the wrapper that gives every section the same card + header --------------
def render_section(module, data, theme) -> None:
    with st.container(border=True):
        header(getattr(module, "TITLE", module.__name__),
               getattr(module, "ICON", ""))
        module.render(data, theme)


def header(title: str, icon: str = "", subtitle: str | None = None) -> None:
    st.markdown(
        f'<h3 style="margin:.2rem 0 .1rem 0;">{icon}&nbsp; {title}</h3>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.markdown(f'<div class="sw-note" style="margin-bottom:.6rem;">{subtitle}</div>',
                    unsafe_allow_html=True)


def kpi_row(items) -> None:
    """items: list of (label, value_str) or (label, value_str, tone) where tone in {'pos','neg'}."""
    cells = ""
    for it in items:
        label, value = it[0], it[1]
        tone = it[2] if len(it) > 2 else None
        color = {"pos": "var(--pos)", "neg": "var(--neg)"}.get(tone, "var(--text)")
        cells += (
            '<div style="flex:1;min-width:130px;">'
            f'<div class="sw-kpi-label">{label}</div>'
            f'<div class="sw-kpi-value" style="color:{color};">{value}</div>'
            '</div>'
        )
    st.markdown(
        f'<div style="display:flex;gap:1.6rem;flex-wrap:wrap;margin:.5rem 0 1.2rem 0;">{cells}</div>',
        unsafe_allow_html=True,
    )


def note(msg: str) -> None:
    st.markdown(f'<div class="sw-note">{msg}</div>', unsafe_allow_html=True)


def empty_state(msg: str) -> None:
    st.markdown(f'<div class="sw-note" style="padding:.4rem 0;">{msg}</div>',
                unsafe_allow_html=True)


# --- formatters (everything renders in tabular mono via the .sw-kpi-value css) -
DASH = "—"


def pct(x, digits: int = 1) -> str:
    if x is None or pd.isna(x):
        return DASH
    return f"{x * 100:.{digits}f}%"


def ratio(x) -> str:
    if x is None or pd.isna(x):
        return DASH
    return f"{x:.2f}\u00d7"  # e.g. 2.41×


def money(x, symbol: str = "$") -> str:
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return DASH
    return f"{symbol}{x:,.2f}"


def big_money(x, symbol: str = "$") -> str:
    """Compact market-cap style: $1.23T / $456.7B / $12.3M."""
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return DASH
    x = float(x)
    for div, suffix in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(x) >= div:
            return f"{symbol}{x / div:.2f}{suffix}"
    return f"{symbol}{x:,.0f}"
