"""
summary_parser.py
-----------------
Extracts the real-time quote snapshot and company metadata for a ticker
using yfinance. Uses ``fast_info`` for numeric price fields (fast, cached
by yfinance) and ``info`` for company metadata.

Returns plain Python dicts — no Django model imports.

Raises
------
InvalidTickerError
    When yfinance returns no usable data (invalid / delisted symbol).
ScrapeError
    When the yfinance API call itself fails.
"""

import logging
from decimal import Decimal, InvalidOperation

import yfinance as yf

from ..exceptions import InvalidTickerError, ScrapeError

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _to_decimal(value, default: Decimal | None = None) -> Decimal | None:
    """Safely coerce any numeric value to Decimal; return *default* on failure."""
    if value is None:
        return default
    try:
        d = Decimal(str(float(value)))
        return d if d.is_finite() else default
    except (InvalidOperation, ValueError, TypeError):
        return default


def _to_int(value, default: int | None = None) -> int | None:
    """Safely coerce any value to int."""
    if value is None:
        return default
    try:
        v = int(value)
        return v
    except (ValueError, TypeError):
        return default


def _first(*values, default=None):
    """Return the first non-None, non-empty, non-zero value from *values*."""
    for v in values:
        if v is not None and v != "" and v != 0 and v is not False:
            return v
    return default


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def parse_summary(symbol: str) -> dict:
    """
    Fetch quote snapshot + company metadata for *symbol* via yfinance.

    Strategy
    --------
    1. ``fast_info`` — lightweight numeric fields (price, volume, etc.)
       Fetched first because it's fast (uses a single JSON endpoint).
    2. ``info``      — company metadata (name, sector, summary, etc.)
       Only needed for less-volatile text fields; fetched second.

    Returns
    -------
    dict with two keys:
        ``ticker_data`` — fields to update on the ``Ticker`` model.
        ``quote_data``  — fields to create a new ``Quote`` row.

    Raises
    ------
    InvalidTickerError
        Symbol is invalid or has no usable market data.
    ScrapeError
        yfinance API call raised an unexpected exception.
    """
    logger.info("[%s] Fetching quote summary via yfinance …", symbol)

    try:
        yf_ticker = yf.Ticker(symbol)
        fast = yf_ticker.fast_info   # LazyLoadedItem — very fast
    except Exception as exc:
        raise ScrapeError(
            f"yfinance.Ticker('{symbol}').fast_info raised: {exc}"
        ) from exc

    # ------------------------------------------------------------------
    # Validity gate — fail fast using fast_info (no heavy .info call)
    # ------------------------------------------------------------------
    try:
        last_price = getattr(fast, "last_price", None)
        quote_type = getattr(fast, "quote_type", None)  # 'EQUITY', 'ETF', etc.
    except (KeyError, Exception) as exc:
        # yfinance raises KeyError('exchangeTimezoneName') and similar errors
        # when the symbol is truly invalid/delisted — treat as hard invalid.
        raise InvalidTickerError(
            f"Ticker '{symbol}' is invalid or delisted — "
            f"yfinance fast_info failed: {exc}"
        ) from exc

    if last_price is None or last_price == 0:
        raise InvalidTickerError(
            f"Ticker '{symbol}' is invalid or delisted — "
            f"yfinance fast_info returned no price data."
        )

    logger.debug("[%s] fast_info OK | price=%.4f | type=%s", symbol, last_price, quote_type)

    # ------------------------------------------------------------------
    # Company metadata via .info (slower, but needed for name/sector/etc.)
    # ------------------------------------------------------------------
    try:
        info: dict = yf_ticker.info or {}
    except Exception as exc:
        logger.warning("[%s] .info failed (%s) — using fast_info fallbacks", symbol, exc)
        info = {}

    # ------------------------------------------------------------------
    # Ticker / company metadata
    # ------------------------------------------------------------------
    ticker_data = {
        "company_name": _first(
            info.get("longName"),
            info.get("shortName"),
            getattr(fast, "name", None),
            default=symbol,
        ),
        "exchange": _first(
            info.get("exchange"),
            getattr(fast, "exchange", None),
            default="",
        ),
        "currency": _first(
            info.get("currency"),
            getattr(fast, "currency", None),
            default="",
        ),
        "sector": info.get("sector") or "",
        "industry": info.get("industry") or "",
        "website": info.get("website") or None,
        "business_summary": info.get("longBusinessSummary") or "",
        "full_time_employees": _to_int(info.get("fullTimeEmployees")),
    }

    # ------------------------------------------------------------------
    # Quote snapshot — prefer fast_info (real-time), fall back to info
    # ------------------------------------------------------------------
    prev_close = _first(
        getattr(fast, "previous_close", None),
        info.get("previousClose"),
        info.get("regularMarketPreviousClose"),
        default=0,
    )
    open_price = _first(
        getattr(fast, "open", None),
        info.get("open"),
        info.get("regularMarketOpen"),
        default=0,
    )
    day_low = _first(
        getattr(fast, "day_low", None),
        info.get("dayLow"),
        info.get("regularMarketDayLow"),
        default=0,
    )
    day_high = _first(
        getattr(fast, "day_high", None),
        info.get("dayHigh"),
        info.get("regularMarketDayHigh"),
        default=0,
    )
    volume = _first(
        getattr(fast, "last_volume", None),
        getattr(fast, "three_month_average_volume", None),
        info.get("volume"),
        info.get("regularMarketVolume"),
        default=0,
    )
    market_cap = _first(
        getattr(fast, "market_cap", None),
        info.get("marketCap"),
        default=0,
    )
    week52_low = _first(
        getattr(fast, "year_low", None),
        info.get("fiftyTwoWeekLow"),
        default=0,
    )
    week52_high = _first(
        getattr(fast, "year_high", None),
        info.get("fiftyTwoWeekHigh"),
        default=0,
    )

    # Change = current − prev_close
    change = (last_price - (prev_close or last_price)) if prev_close else 0
    change_pct = (
        info.get("regularMarketChangePercent")
        or (change / prev_close * 100 if prev_close else 0)
    )

    quote_data = {
        "current_price": _to_decimal(last_price, Decimal("0")),
        "change": _to_decimal(change, Decimal("0")),
        "change_percent": _to_decimal(change_pct, Decimal("0")),
        "previous_close": _to_decimal(prev_close, Decimal("0")),
        "open_price": _to_decimal(open_price, Decimal("0")),
        "days_low": _to_decimal(day_low, Decimal("0")),
        "days_high": _to_decimal(day_high, Decimal("0")),
        "week52_low": _to_decimal(week52_low, Decimal("0")),
        "week52_high": _to_decimal(week52_high, Decimal("0")),
        "volume": _to_int(volume, 0),
        "market_cap": _to_int(market_cap, 0),
        "pe_ratio": _to_decimal(info.get("trailingPE")),   # nullable
        "eps": _to_decimal(info.get("trailingEps")),        # nullable
    }

    return {"ticker_data": ticker_data, "quote_data": quote_data}
