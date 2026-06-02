"""
Persistence for qualitative judgements (rating + notes) per ticker.
Shares the same SQLite DB as the price/fundamentals cache.
The qualitative sections (qual_*.py) will read/write through here.
"""
import sqlite3
import time

import config


def _conn():
    c = sqlite3.connect(config.DB_PATH)
    c.execute(
        "CREATE TABLE IF NOT EXISTS qualitative "
        "(ticker TEXT, item TEXT, rating TEXT, notes TEXT, updated_at REAL, "
        "PRIMARY KEY (ticker, item))"
    )
    return c


def load(ticker: str) -> dict:
    """Return {item: {'rating': ..., 'notes': ...}} for a ticker."""
    with _conn() as c:
        rows = c.execute(
            "SELECT item, rating, notes FROM qualitative WHERE ticker=?",
            (ticker.upper(),),
        ).fetchall()
    return {item: {"rating": rating, "notes": notes} for item, rating, notes in rows}


def save(ticker: str, item: str, rating: str, notes: str) -> None:
    with _conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO qualitative "
            "(ticker, item, rating, notes, updated_at) VALUES (?, ?, ?, ?, ?)",
            (ticker.upper(), item, rating, notes, time.time()),
        )
