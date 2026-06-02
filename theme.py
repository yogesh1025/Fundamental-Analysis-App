"""
GLOBAL theme tokens ONLY — colours, fonts, the page CSS, and the Plotly styling.
This file owns the look + reusable chart builders; sections own their own layout.
System theme (follow OS) needs a JS shim — follow-up. For now: Dark / Light, default Dark.
"""
from dataclasses import dataclass

import plotly.graph_objects as go
import streamlit as st

DISPLAY_FONT = "Fraunces"
BODY_FONT = "Hanken Grotesk"
MONO_FONT = "IBM Plex Mono"


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    surface: str
    surface_2: str
    text: str
    text_muted: str
    border: str
    grid: str
    accent: str
    positive: str
    negative: str


DARK = Theme(
    name="Dark", bg="#0e1116", surface="#161b22", surface_2="#1c232c",
    text="#e8e6e1", text_muted="#8b949e", border="#2a313c", grid="#222a34",
    accent="#d9a441", positive="#3fb950", negative="#f85149",
)

LIGHT = Theme(
    name="Light", bg="#f5f1e8", surface="#fffdf8", surface_2="#efe9dc",
    text="#1b1b18", text_muted="#6b6760", border="#ddd5c5", grid="#e7e0d2",
    accent="#9a6b1f", positive="#1a7f37", negative="#cf222e",
)

THEMES = {"Dark": DARK, "Light": LIGHT}


def get_theme(mode: str) -> Theme:
    return THEMES.get(mode, DARK)


_STATIC_CSS = """
.stApp { background: var(--bg); color: var(--text); font-family: var(--body); }
h1, h2, h3, h4 { font-family: var(--display); color: var(--text); letter-spacing: -0.01em; font-weight: 600; }
.mono, .sw-kpi-value { font-family: var(--mono); font-variant-numeric: tabular-nums; }
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1120px; }
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--surface); border: 1px solid var(--border) !important;
  border-radius: 14px; padding: 0.4rem 0.4rem;
}
.sw-eyebrow { font-family: var(--body); text-transform: uppercase; letter-spacing: 0.14em;
  font-size: 0.72rem; color: var(--muted); }
.sw-kpi-label { color: var(--muted); font-size: 0.8rem; }
.sw-kpi-value { font-size: 1.5rem; color: var(--text); line-height: 1.2; }
.sw-note { color: var(--muted); font-size: 0.85rem; line-height: 1.5; }
section[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--border); }
"""

_FONT_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,700&"
    "family=Hanken+Grotesk:wght@400;500;600&"
    "family=IBM+Plex+Mono:wght@400;500;600&display=swap');"
)


def apply_theme(theme: Theme) -> None:
    vars_css = (
        f"--bg:{theme.bg};--surface:{theme.surface};--surface-2:{theme.surface_2};"
        f"--text:{theme.text};--muted:{theme.text_muted};--border:{theme.border};"
        f"--accent:{theme.accent};--pos:{theme.positive};--neg:{theme.negative};"
        f"--display:'{DISPLAY_FONT}',Georgia,serif;"
        f"--body:'{BODY_FONT}',system-ui,sans-serif;"
        f"--mono:'{MONO_FONT}',ui-monospace,monospace;"
    )
    css = _FONT_IMPORT + "\n:root{" + vars_css + "}\n" + _STATIC_CSS
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def style_fig(fig, theme: Theme, height: int = 320):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=f"{MONO_FONT}, monospace", color=theme.text, size=12),
        title=dict(font=dict(family=f"{DISPLAY_FONT}, serif", size=15, color=theme.text), x=0, xanchor="left"),
        margin=dict(l=8, r=8, t=42, b=8),
        colorway=[theme.accent, theme.text_muted, theme.positive],
        bargap=0.4, bargroupgap=0.08,
        legend=dict(orientation="h", y=-0.18, font=dict(color=theme.text_muted)),
        xaxis=dict(gridcolor=theme.grid, zeroline=False, showline=False, tickfont=dict(color=theme.text_muted)),
        yaxis=dict(gridcolor=theme.grid, zeroline=False, tickfont=dict(color=theme.text_muted)),
        hoverlabel=dict(font_family=f"{MONO_FONT}, monospace", bgcolor=theme.surface_2,
                        bordercolor=theme.border, font_color=theme.text),
    )
    return fig


def gauge(value, theme: Theme, title="", vmin=0, vmax=100, suffix="",
          good_from=None, good_to=None, height=230):
    steps = []
    if good_from is not None and good_to is not None:
        steps.append({"range": [good_from, good_to], "color": theme.surface_2})
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix": suffix, "font": {"family": MONO_FONT, "color": theme.text, "size": 30}},
        title={"text": title, "font": {"family": DISPLAY_FONT, "size": 14, "color": theme.text_muted}},
        gauge={
            "axis": {"range": [vmin, vmax], "tickcolor": theme.text_muted,
                     "tickfont": {"color": theme.text_muted, "size": 10}},
            "bar": {"color": theme.accent, "thickness": 0.30},
            "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
            "steps": steps,
        },
    ))
    fig.update_layout(height=height, margin=dict(l=24, r=24, t=46, b=10),
                      paper_bgcolor="rgba(0,0,0,0)", font=dict(color=theme.text))
    return fig


def donut(labels, values, theme: Theme, title="", height=260, colors=None):
    palette = colors or [theme.accent, theme.text_muted, theme.surface_2,
                         theme.positive, theme.negative]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.62, sort=False,
        marker=dict(colors=palette, line=dict(color=theme.surface, width=2)),
        textfont=dict(family=BODY_FONT, color=theme.text, size=12),
        hovertemplate="%{label}: %{percent}<extra></extra>",
    ))
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=42, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        title=dict(text=title, font=dict(family=DISPLAY_FONT, size=15, color=theme.text), x=0, xanchor="left"),
        showlegend=True, legend=dict(font=dict(color=theme.text_muted)),
    )
    return fig
