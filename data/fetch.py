"""
Raw yfinance pulls. The only module that touches the network.
Every frame is fetched defensively so one missing piece never breaks the bundle.
"""
import time

import yfinance as yf


def _safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


def fetch_bundle(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    info = _safe(lambda: t.info, {}) or {}
    return {
        "ticker": ticker,
        "info": info,
        "price": _safe(lambda: t.history(period="5y", auto_adjust=False)),
        "dividends": _safe(lambda: t.dividends),
        "shares": _safe(lambda: t.get_shares_full(start="2019-01-01")),
        "income_annual": _safe(lambda: t.income_stmt),
        "income_quarterly": _safe(lambda: t.quarterly_income_stmt),
        "balance_annual": _safe(lambda: t.balance_sheet),
        "cashflow_annual": _safe(lambda: t.cashflow),
        "news": _safe(lambda: t.news, []) or [],
        "fetched_at": time.time(),
    }
