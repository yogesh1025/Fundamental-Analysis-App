"""
Pure metric computations: raw frames in -> numbers / Series out.
No fetching, no Streamlit. All pure functions, trivially unit-testable.

Statement row labels follow modern yfinance conventions, each with fallbacks.
If a metric shows "—" on real data, the label just needs adding to the right
candidate list (printing df.index.tolist() reveals what that ticker actually uses).
"""
import pandas as pd


def _row(df, *names):
    if df is None or getattr(df, "empty", True):
        return None
    idx = {str(i).lower(): i for i in df.index}
    for n in names:
        if n.lower() in idx:
            return df.loc[idx[n.lower()]]
    return None


def safe_div(a, b):
    try:
        if a is None or b is None or pd.isna(a) or pd.isna(b) or b == 0:
            return None
        return a / b
    except Exception:
        return None


def series_by_year(df, *names, years=5):
    """A statement row as a year-indexed float Series (oldest -> newest)."""
    row = _row(df, *names)
    if row is None:
        return pd.Series(dtype=float)
    out = row.copy()
    out.index = pd.to_datetime(out.index).year
    return out.sort_index().tail(years).astype(float)


def latest(df, *names):
    s = series_by_year(df, *names, years=1)
    return float(s.iloc[-1]) if not s.empty and pd.notna(s.iloc[-1]) else None


def info_num(info, *keys):
    for k in keys:
        v = info.get(k)
        if v is not None and not (isinstance(v, float) and pd.isna(v)):
            return v
    return None


def cagr(series):
    s = series.dropna()
    s = s[s > 0]
    if len(s) < 2:
        return None
    span = int(s.index[-1] - s.index[0])
    if span <= 0:
        return None
    return (float(s.iloc[-1]) / float(s.iloc[0])) ** (1 / span) - 1


def yoy(series):
    s = series.dropna()
    if len(s) < 2 or s.iloc[-2] == 0:
        return None
    return float(s.iloc[-1]) / float(s.iloc[-2]) - 1


def annual_dividends(dividends, years: int = 5) -> pd.Series:
    if dividends is None or len(dividends) == 0:
        return pd.Series(dtype=float)
    s = dividends.copy()
    s.index = pd.to_datetime(s.index)
    return s.groupby(s.index.year).sum().tail(years)


def annual_eps(income_annual, years: int = 5) -> pd.Series:
    return series_by_year(income_annual, "Diluted EPS", "Basic EPS", years=years)


def payout_ratio(dividends, income_annual, years: int = 5) -> pd.Series:
    dps = annual_dividends(dividends, years * 2)
    eps = annual_eps(income_annual, years * 2)
    rows = {}
    for y in sorted(set(dps.index) & set(eps.index)):
        r = safe_div(float(dps[y]), float(eps[y]))
        if r is not None and r >= 0:
            rows[y] = r
    return pd.Series(rows, dtype=float).tail(years)


def ttm_dividend(dividends):
    if dividends is None or len(dividends) == 0:
        return None
    s = dividends.copy()
    s.index = pd.to_datetime(s.index)
    return float(s[s.index > s.index.max() - pd.Timedelta(days=365)].sum())


def dividend_yield(dividends, price_now):
    return safe_div(ttm_dividend(dividends), price_now)


def dividend_cagr(dividends, years: int = 5):
    return cagr(annual_dividends(dividends, years + 1))


def coverage_latest(dividends, income_annual):
    dps = annual_dividends(dividends, 1)
    eps = annual_eps(income_annual, 1)
    if dps.empty or eps.empty:
        return None
    return safe_div(float(eps.iloc[-1]), float(dps.iloc[-1]))


def valuation_multiples(info) -> dict:
    return {
        "P/E (TTM)": info_num(info, "trailingPE"),
        "Forward P/E": info_num(info, "forwardPE"),
        "P/B": info_num(info, "priceToBook"),
        "P/S": info_num(info, "priceToSalesTrailing12Months"),
        "EV/EBITDA": info_num(info, "enterpriseToEbitda"),
        "EV/Revenue": info_num(info, "enterpriseToRevenue"),
        "PEG": info_num(info, "pegRatio", "trailingPegRatio"),
    }


def _shares_to_series(shares):
    if shares is None:
        return None
    s = shares
    if hasattr(s, "columns"):
        s = s.iloc[:, 0]
    if s is None or len(s) == 0:
        return None
    s = s.copy()
    s.index = pd.to_datetime(s.index)
    return s


def market_cap_by_year(price, shares, info, years: int = 5) -> pd.Series:
    if price is None or price.empty:
        return pd.Series(dtype=float)
    close = price["Close"].copy()
    close.index = pd.to_datetime(close.index)
    yep = close.groupby(close.index.year).last()
    ss = _shares_to_series(shares)
    if ss is not None:
        yes = ss.groupby(ss.index.year).last()
        mc = (yep * yes).dropna()
        if not mc.empty:
            return mc.tail(years)
    so = info_num(info, "sharesOutstanding")
    if so:
        return (yep * so).tail(years)
    return pd.Series(dtype=float)


def margins_by_year(income_annual, years: int = 5) -> pd.DataFrame:
    rev = series_by_year(income_annual, "Total Revenue", "Operating Revenue", years=years)
    if rev.empty:
        return pd.DataFrame()
    gross = series_by_year(income_annual, "Gross Profit", years=years)
    op = series_by_year(income_annual, "Operating Income", "EBIT", years=years)
    net = series_by_year(income_annual, "Net Income", "Net Income Common Stockholders", years=years)
    out = pd.DataFrame(index=rev.index)
    out["Gross"] = (gross / rev) if not gross.empty else None
    out["Operating"] = (op / rev) if not op.empty else None
    out["Net"] = (net / rev) if not net.empty else None
    return out


def returns_snapshot(info) -> dict:
    return {
        "ROE": info_num(info, "returnOnEquity"),
        "ROA": info_num(info, "returnOnAssets"),
        "Net margin": info_num(info, "profitMargins"),
        "Operating margin": info_num(info, "operatingMargins"),
        "Gross margin": info_num(info, "grossMargins"),
    }


def cashflow_by_year(cashflow_annual, years: int = 5) -> pd.DataFrame:
    ocf = series_by_year(cashflow_annual, "Operating Cash Flow",
                         "Cash Flow From Continuing Operating Activities", years=years)
    capex = series_by_year(cashflow_annual, "Capital Expenditure", "Capital Expenditures", years=years)
    fcf = series_by_year(cashflow_annual, "Free Cash Flow", years=years)
    if fcf.empty and not ocf.empty and not capex.empty:
        fcf = ocf + capex
    out = pd.DataFrame(index=ocf.index if not ocf.empty else fcf.index)
    if not ocf.empty:
        out["Operating CF"] = ocf
    if not capex.empty:
        out["CapEx"] = capex.abs()
    if not fcf.empty:
        out["Free CF"] = fcf
    return out


def fcf_snapshot(info, cashflow_annual) -> dict:
    fcf = info_num(info, "freeCashflow")
    if fcf is None:
        fcf = latest(cashflow_annual, "Free Cash Flow")
    mcap = info_num(info, "marketCap")
    rev = info_num(info, "totalRevenue")
    return {
        "FCF yield": safe_div(fcf, mcap),
        "FCF margin": safe_div(fcf, rev),
        "Free cash flow": fcf,
    }


def revenue_by_year(income_annual, years: int = 5) -> pd.Series:
    return series_by_year(income_annual, "Total Revenue", "Operating Revenue", years=years)


def growth_snapshot(income_annual, years: int = 5) -> dict:
    rev = revenue_by_year(income_annual, years + 1)
    eps = annual_eps(income_annual, years + 1)
    return {
        "Revenue CAGR": cagr(rev),
        "EPS CAGR": cagr(eps),
        "Revenue YoY": yoy(rev),
        "EPS YoY": yoy(eps),
    }


def capital_structure(balance_annual, info):
    debt = latest(balance_annual, "Total Debt") or info_num(info, "totalDebt")
    equity = latest(balance_annual, "Stockholders Equity",
                    "Total Stockholder Equity", "Common Stock Equity")
    return debt, equity


def balance_snapshot(info, balance_annual) -> dict:
    d2e = info_num(info, "debtToEquity")
    if d2e is not None:
        d2e = d2e / 100.0
    return {
        "Debt / Equity": d2e,
        "Current ratio": info_num(info, "currentRatio"),
        "Quick ratio": info_num(info, "quickRatio"),
        "Total cash": info_num(info, "totalCash"),
        "Total debt": info_num(info, "totalDebt"),
    }


def net_debt(info, balance_annual):
    nd = latest(balance_annual, "Net Debt")
    if nd is not None:
        return nd
    debt = info_num(info, "totalDebt")
    cash = info_num(info, "totalCash")
    if debt is None or cash is None:
        return None
    return debt - cash


def interest_coverage(income_annual):
    ebit = latest(income_annual, "EBIT", "Operating Income")
    interest = latest(income_annual, "Interest Expense")
    if interest is not None:
        interest = abs(interest)
    return safe_div(ebit, interest)


def fiftytwo_week_position(info, price_now):
    lo = info_num(info, "fiftyTwoWeekLow")
    hi = info_num(info, "fiftyTwoWeekHigh")
    if lo is None or hi is None or hi == lo or price_now is None:
        return None
    return max(0.0, min(1.0, (price_now - lo) / (hi - lo)))


def ownership_breakdown(info):
    inst = info_num(info, "heldPercentInstitutions") or 0.0
    insiders = info_num(info, "heldPercentInsiders") or 0.0
    inst = min(max(inst, 0.0), 1.0)
    insiders = min(max(insiders, 0.0), 1.0)
    public = max(0.0, 1.0 - inst - insiders)
    if inst == 0 and insiders == 0:
        return None
    return {"Institutions": inst, "Insiders": insiders, "Retail / other": public}


def momentum_snapshot(info, price_now):
    ma200 = info_num(info, "twoHundredDayAverage")
    ma50 = info_num(info, "fiftyDayAverage")
    return {
        "Beta": info_num(info, "beta"),
        "vs 50D avg": safe_div(price_now, ma50) - 1 if (price_now and ma50) else None,
        "vs 200D avg": safe_div(price_now, ma200) - 1 if (price_now and ma200) else None,
        "52W low": info_num(info, "fiftyTwoWeekLow"),
        "52W high": info_num(info, "fiftyTwoWeekHigh"),
    }
