"""
history_parser.py
-----------------
Extracts the last 3 months of daily OHLCV candles for a ticker via
yfinance. Returns a plain list of dicts — no Django model imports.

Raises
------
ScrapeError
    When yfinance raises an unexpected exception.
"""

import logging
from decimal import Decimal, InvalidOperation

import yfinance as yf

from ..exceptions import ScrapeError

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _to_decimal(value, default: Decimal | None = None) -> Decimal | None:
    if value is None:
        return default
    try:
        d = Decimal(str(float(value)))
        # Reject NaN / Infinity which Decimal accepts but Postgres rejects
        if not d.is_finite():
            return default
        return d
    except (InvalidOperation, ValueError, TypeError):
        return default


def _to_int(value, default: int = 0) -> int:
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def parse_history(symbol: str, period: str = "3mo") -> list[dict]:
    """
    Fetch *period* worth of daily OHLCV data for *symbol* via yfinance.

    Parameters
    ----------
    symbol : str
        Ticker symbol (e.g. ``"AAPL"``).
    period : str
        yfinance period string (default ``"3mo"`` for 3 calendar months).

    Returns
    -------
    list[dict]
        Each dict contains:
        ``date``, ``open_price``, ``high_price``, ``low_price``,
        ``close_price``, ``volume``.
        Missing individual values are stored as ``None`` — the run never
        crashes due to a single bad row.

    Raises
    ------
    ScrapeError
        When yfinance raises an unexpected exception at the API call level.
    """
    logger.info("[%s] Fetching %s historical prices via yfinance …", symbol, period)

    try:
        yf_ticker = yf.Ticker(symbol)
        hist = yf_ticker.history(period=period)
    except Exception as exc:
        raise ScrapeError(
            f"yfinance.Ticker('{symbol}').history() raised: {exc}"
        ) from exc

    if hist is None or (hasattr(hist, "empty") and hist.empty):
        logger.warning("[%s] No historical data returned", symbol)
        return []

    records: list[dict] = []

    for idx, row in hist.iterrows():
        try:
            # idx is a pandas Timestamp (timezone-aware or naive)
            date = idx.date() if hasattr(idx, "date") else idx

            record = {
                "date": date,
                "open_price": _to_decimal(row.get("Open")),
                "high_price": _to_decimal(row.get("High")),
                "low_price": _to_decimal(row.get("Low")),
                "close_price": _to_decimal(row.get("Close")),
                "volume": _to_int(row.get("Volume"), 0),
            }
            records.append(record)

        except Exception as exc:  # noqa: BLE001
            logger.warning("[%s] Skipping bad history row at %s: %s", symbol, idx, exc)
            continue

    logger.info("[%s] Parsed %d historical candles", symbol, len(records))
    return records
