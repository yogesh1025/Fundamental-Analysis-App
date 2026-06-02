"""
Entry point — keep this thin. Page config, theme, searchable sidebar, data load,
then loop whichever registry is active (dev.py while iterating, stable.py once final).
"""
import streamlit as st

import config
import theme as T
from data import load_stock
from data.universe import load_universe
from sections._base import render_section

import dev as registry          # <- switch to `import stable as registry` to show only finalised sections

st.set_page_config(
    page_title=config.APP_NAME,
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(ttl=86400, show_spinner=False)
def get_universe():
    """S&P 500 + ASX 200 {ticker: name}. Cached in-memory for the day; SQLite persists it across restarts."""
    return load_universe()


# --- Sidebar: searchable ticker picker ----------------------------------------
with st.sidebar:
    st.markdown(f"### {config.APP_ICON} {config.APP_NAME}")

    universe = get_universe()
    tickers = sorted(universe.keys())
    default = config.DEFAULT_TICKER if config.DEFAULT_TICKER in universe else (tickers[0] if tickers else "AAPL")

    picked = st.selectbox(
        "Search ticker or company",
        options=tickers,
        index=tickers.index(default) if default in tickers else 0,
        format_func=lambda t: f"{t} \u2014 {universe.get(t, '')}".strip(" \u2014"),
        help="Type a symbol or company name \u2014 S&P 500 + ASX 200. The list filters as you type.",
    )
    custom = st.text_input(
        "\u2026or any other ticker", value="",
        placeholder="e.g. TSM, 7203.T, RIO.L",
    ).strip().upper()
    ticker = custom or picked

    mode = st.radio("Theme", ["Dark", "Light"], horizontal=True, index=0)
    if st.button("\u21bb  Refresh data (ignore cache)", use_container_width=True):
        st.session_state["_force_refresh"] = True

# --- Theme (apply once, before any section) -----------------------------------
theme = T.get_theme(mode)
T.apply_theme(theme)

if not ticker:
    st.info("Search for a ticker in the sidebar to begin.")
    st.stop()

# --- Data ---------------------------------------------------------------------
force = st.session_state.pop("_force_refresh", False)
with st.spinner(f"Loading {ticker}\u2026"):
    try:
        data = load_stock(ticker, force=force)
    except Exception as e:
        st.error(f"Could not load **{ticker}**: {e}")
        st.stop()

if (data.price is None or data.price.empty) and not data.info:
    st.error(f"No data found for **{ticker}**. Check the symbol (ASX needs the .AX suffix).")
    st.stop()

# --- Title --------------------------------------------------------------------
st.markdown(
    f"<h1 style='margin:0 0 .1rem 0;'>{data.name}</h1>"
    f"<div class='sw-eyebrow'>{ticker} &middot; data cached \u2264 24h</div>",
    unsafe_allow_html=True,
)
st.write("")

# --- Sections -----------------------------------------------------------------
for section in registry.SECTIONS:
    render_section(section, data, theme)
