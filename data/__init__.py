"""
Data layer entry point.
    from data import load_stock
    data = load_stock("CBA.AX")
"""
from dataclasses import dataclass
from typing import Optional

import pandas as pd

from . import cache, fetch


@dataclass
class StockData:
    ticker: str
    info: dict
    price: Optional[pd.DataFrame]
    dividends: Optional[pd.Series]
    shares: Optional[object]
    income_annual: Optional[pd.DataFrame]
    income_quarterly: Optional[pd.DataFrame]
    balance_annual: Optional[pd.DataFrame]
    cashflow_annual: Optional[pd.DataFrame]
    news: list
    fetched_at: float

    @property
    def name(self) -> str:
        return self.info.get("longName") or self.info.get("shortName") or self.ticker

    @property
    def currency(self) -> str:
        return self.info.get("currency", "USD")

    @property
    def price_now(self):
        if self.price is not None and not self.price.empty:
            return float(self.price["Close"].iloc[-1])
        return self.info.get("currentPrice")


def _to_stockdata(b: dict) -> StockData:
    return StockData(
        ticker=b["ticker"],
        info=b.get("info") or {},
        price=b.get("price"),
        dividends=b.get("dividends"),
        shares=b.get("shares"),
        income_annual=b.get("income_annual"),
        income_quarterly=b.get("income_quarterly"),
        balance_annual=b.get("balance_annual"),
        cashflow_annual=b.get("cashflow_annual"),
        news=b.get("news") or [],
        fetched_at=b.get("fetched_at", 0.0),
    )


def load_stock(ticker: str, force: bool = False) -> StockData:
    ticker = ticker.strip().upper()
    if not force:
        cached = cache.get(ticker)
        if cached is not None:
            return _to_stockdata(cached)
    bundle = fetch.fetch_bundle(ticker)
    cache.put(ticker, bundle)
    return _to_stockdata(bundle)
