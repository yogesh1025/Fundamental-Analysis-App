"""
Global configuration constants.
Import-only — no logic, no Streamlit calls.
"""
from pathlib import Path

APP_NAME = "Stockwise"
APP_ICON = "📈"

# --- Paths / cache ------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = str(BASE_DIR / "stockwise.db")     # sqlite: price/fundamentals cache + qualitative notes
CACHE_TTL_SECONDS = 24 * 60 * 60             # "data within 24h" requirement

# --- Defaults -----------------------------------------------------------------
DEFAULT_TICKER = "AAPL"
DEFAULT_MODE = "Dark"                        # "Dark" | "Light"  (System = follow-up, needs JS shim)
HISTORY_YEARS = 5                            # years shown in the per-year charts

# --- Index constituent sources (used later by data/universe.py) ---------------
SP500_WIKI = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
ASX200_WIKI = "https://en.wikipedia.org/wiki/S%26P/ASX_200"
