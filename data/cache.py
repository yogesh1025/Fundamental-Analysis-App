"""
SQLite cache: one pickled raw-data bundle per ticker, plus a 24h freshness check.
Sections never call this directly — data.load_stock() does.
"""
import pickle
import sqlite3
import time

import config


def _conn():
    c = sqlite3.connect(config.DB_PATH)
    c.execute(
        "CREATE TABLE IF NOT EXISTS bundle "
        "(ticker TEXT PRIMARY KEY, payload BLOB, fetched_at REAL)"
    )
    return c


def get(ticker: str, ttl: int = config.CACHE_TTL_SECONDS):
    """Return the cached bundle dict if present and fresher than ttl, else None."""
    with _conn() as c:
        row = c.execute(
            "SELECT payload, fetched_at FROM bundle WHERE ticker=?", (ticker,)
        ).fetchone()
    if not row:
        return None
    payload, fetched_at = row
    if time.time() - fetched_at > ttl:
        return None  # stale -> caller refetches
    return pickle.loads(payload)


def put(ticker: str, bundle: dict) -> None:
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO bundle (ticker, payload, fetched_at) VALUES (?, ?, ?)",
            (ticker, pickle.dumps(bundle), time.time()),
        )


def age_seconds(ticker: str):
    """Seconds since this ticker was last cached, or None if never."""
    with _conn() as c:
        row = c.execute(
            "SELECT fetched_at FROM bundle WHERE ticker=?", (ticker,)
        ).fetchone()
    return None if not row else time.time() - row[0]
