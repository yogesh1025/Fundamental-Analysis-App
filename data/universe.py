"""
S&P 500 + ASX 200 constituents for the search box.

Fetched from Wikipedia (ticker + company name), cached in SQLite, refreshed
weekly (constituents change rarely). If a fetch fails, the last cache is reused;
if there's no cache at all, a small built-in fallback keeps the box usable.
"""
import json
import sqlite3
import time

import pandas as pd

import config

_TTL = 7 * 24 * 3600  # weekly refresh is plenty for index membership

FALLBACK = {
    "AAPL": "Apple Inc.", "MSFT": "Microsoft", "GOOGL": "Alphabet",
    "AMZN": "Amazon", "NVDA": "NVIDIA", "META": "Meta Platforms",
    "CBA.AX": "Commonwealth Bank", "BHP.AX": "BHP Group", "CSL.AX": "CSL Limited",
    "WBC.AX": "Westpac", "NAB.AX": "National Australia Bank",
}


def _conn():
    c = sqlite3.connect(config.DB_PATH)
    c.execute("CREATE TABLE IF NOT EXISTS universe "
              "(id INTEGER PRIMARY KEY CHECK (id = 1), payload TEXT, fetched_at REAL)")
    return c


def _read_tables(url):
    """Fetch with a real User-Agent (Wikipedia 403s the default urllib UA), then parse."""
    import requests
    html = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (Stockwise)"}, timeout=20).text
    return pd.read_html(html)


def _fetch_sp500(reader=_read_tables):
    out = {}
    for df in reader(config.SP500_WIKI):
        cols = {str(c).lower(): c for c in df.columns}
        sym_col = next((cols[k] for k in cols if k in ("symbol", "ticker")), None)
        name_col = next((cols[k] for k in cols if k in ("security", "company", "name")), None)
        if sym_col and name_col:
            for _, r in df.iterrows():
                sym = str(r[sym_col]).strip().upper().replace(".", "-")  # BRK.B -> BRK-B for yfinance
                name = str(r[name_col]).strip()
                if sym and sym != "NAN":
                    out[sym] = name
            break
    return out


def _fetch_asx200(reader=_read_tables):
    out = {}
    for df in reader(config.ASX200_WIKI):
        cols = {str(c).lower(): c for c in df.columns}
        code_col = next((cols[k] for k in cols if "code" in k or "ticker" in k or "asx" in k), None)
        name_col = next((cols[k] for k in cols if "company" in k or "name" in k), None)
        if code_col and name_col:
            for _, r in df.iterrows():
                code = str(r[code_col]).strip().upper()
                name = str(r[name_col]).strip()
                if code.isalpha() and 1 <= len(code) <= 4:          # ASX codes are 1-4 letters
                    out[f"{code}.AX"] = name                          # yfinance needs the .AX suffix
            if out:
                break
    return out


def _fetch_all(reader=_read_tables) -> dict:
    items = {}
    for fn in (_fetch_sp500, _fetch_asx200):
        try:
            items.update(fn(reader))
        except Exception:
            pass
    return items


def load_universe(force: bool = False) -> dict:
    """Return {ticker: company_name}. Cached weekly in SQLite, with graceful fallback."""
    if not force:
        with _conn() as c:
            row = c.execute("SELECT payload, fetched_at FROM universe WHERE id = 1").fetchone()
        if row and time.time() - row[1] < _TTL:
            return json.loads(row[0])

    items = _fetch_all()
    if items:
        with _conn() as c:
            c.execute("INSERT OR REPLACE INTO universe (id, payload, fetched_at) VALUES (1, ?, ?)",
                      (json.dumps(items), time.time()))
        return items

    # fetch failed -> reuse last cache (even if stale), else built-in fallback
    with _conn() as c:
        row = c.execute("SELECT payload FROM universe WHERE id = 1").fetchone()
    return json.loads(row[0]) if row else dict(FALLBACK)
