"""Overview: the at-a-glance snapshot — price, change, size, sector, business summary."""
import streamlit as st

from sections import _base as ui

TITLE = "Overview"
ICON = "\U0001F3E2"  # 🏢


def render(data, theme) -> None:
    info = data.info
    price = data.price_now

    day_change = None
    if data.price is not None and len(data.price) > 1:
        prev = float(data.price["Close"].iloc[-2])
        if prev:
            day_change = (price - prev) / prev

    ui.kpi_row([
        (f"Price ({data.currency})", ui.money(price, "")),
        ("Day change", ui.pct(day_change), "pos" if (day_change or 0) >= 0 else "neg"),
        ("Market cap", ui.big_money(info.get("marketCap"), "")),
        ("Sector", info.get("sector") or ui.DASH),
    ])

    summary = info.get("longBusinessSummary")
    if summary:
        text = summary if len(summary) <= 360 else summary[:360].rsplit(" ", 1)[0] + "\u2026"
        ui.note(text)
