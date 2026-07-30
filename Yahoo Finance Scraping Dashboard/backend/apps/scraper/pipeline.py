"""
pipeline.py
-----------
Orchestrates the three scraping steps (summary, history, news) for a single
ticker symbol and persists results to the database.

Contract
--------
* Returns a plain dict — NEVER imports DRF serializers or views.
* Each of the three steps runs inside its own try/except block.
* Missing fields are stored as None; the run never crashes on bad data.
* Fails immediately with InvalidTickerError for unknown/delisted symbols.
* Database writes use ``transaction.atomic()`` + ``update_or_create``.
* Quote rows are append-only (a new row per run, never updated).
* Exactly ONE ``ScrapeLog`` row is written for every call, regardless of
  success or failure.
"""

import logging
import threading
from datetime import datetime, timezone

from django.db import transaction

from apps.tickers.models import (
    HistoricalPrice,
    NewsArticle,
    Quote,
    ScrapeLog,
    Ticker,
)
from .exceptions import InvalidTickerError, ScrapeError
from .parsers.history_parser import parse_history
from .parsers.news_parser import parse_news
from .parsers.summary_parser import parse_summary

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _now() -> datetime:
    return datetime.now(tz=timezone.utc)


def _write_scrape_log(
    ticker_obj: Ticker | None,
    status: str,
    started_at: datetime,
    records_affected: int,
    error_message: str | None,
) -> ScrapeLog:
    finished_at = _now()
    log_entry = ScrapeLog.objects.create(
        ticker=ticker_obj,
        status=status,
        started_at=started_at,
        finished_at=finished_at,
        records_affected=records_affected,
        error_message=error_message,
    )
    duration = (finished_at - started_at).total_seconds()
    logger.info(
        "ScrapeLog written: status=%s | records=%d | duration=%.2fs",
        status, records_affected, duration,
    )
    return log_entry


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def run_scrape(symbol: str, async_history_news: bool = False) -> dict:
    """
    Run the full scrape pipeline for *symbol*.

    Steps
    -----
    1. **Summary**   — quote snapshot + company metadata (via yfinance.info)
    2. **History**   — 3-month daily OHLCV (via yfinance.history)
    3. **News**      — recent articles (via yfinance.news)

    Each step is independently wrapped; partial failures yield status
    ``'PARTIAL'``. All three failing yields ``'FAILED'``.

    Parameters
    ----------
    symbol : str
        Ticker symbol to scrape (case-insensitive; normalised to uppercase).
    async_history_news : bool
        If True, runs history and news scraping in a background thread and returns immediately after summary.

    Returns
    -------
    dict
        ``{status, records_affected, error_message, steps}``

    Raises
    ------
    InvalidTickerError
        Re-raised after writing a FAILED ScrapeLog so the caller (management
        command) can display a clear user-facing message.
    """
    symbol = symbol.strip().upper()
    started_at = _now()

    logger.info("=" * 60)
    logger.info("Starting scrape pipeline for: %s", symbol)

    # Resolved to a DB object once we have a confirmed valid ticker
    ticker_obj: Ticker | None = None

    # Try to fetch an existing Ticker row (doesn't create one yet — we only
    # persist after confirming the symbol is valid via parse_summary)
    try:
        ticker_obj = Ticker.objects.get(symbol=symbol)
    except Ticker.DoesNotExist:
        pass  # will be created inside the summary step below

    records_affected = 0
    error_parts: list[str] = []

    summary_ok = False
    history_ok = False
    news_ok = False

    # ==============================================================
    # Step 1 — Quote snapshot + company metadata
    # ==============================================================
    try:
        logger.info("[%s] Step 1/3: Parsing summary …", symbol)
        summary = parse_summary(symbol)
        ticker_data: dict = summary["ticker_data"]
        quote_data: dict = summary["quote_data"]

        with transaction.atomic():
            # Upsert Ticker row — create if first time, update metadata always
            ticker_obj, _ = Ticker.objects.update_or_create(
                symbol=symbol,
                defaults={
                    **ticker_data,
                    "last_scraped_at": started_at,
                },
            )

            # Quote is APPEND-ONLY — always create a new row
            Quote.objects.create(ticker=ticker_obj, **quote_data)
            records_affected += 1

        summary_ok = True
        logger.info("[%s] Step 1 OK — quote saved (price=%s)", symbol, quote_data["current_price"])

    except InvalidTickerError as exc:
        # Hard stop — write FAILED log and re-raise
        logger.error("[%s] INVALID TICKER: %s", symbol, exc)
        _write_scrape_log(ticker_obj, "FAILED", started_at, 0, str(exc))
        raise  # propagated to management command

    except Exception as exc:  # noqa: BLE001
        msg = f"Summary step failed: {exc}"
        error_parts.append(msg)
        logger.error("[%s] %s", symbol, msg, exc_info=True)

    if not summary_ok:
        final_status = "FAILED"
        error_message = "; ".join(error_parts) if error_parts else None
        _write_scrape_log(ticker_obj, final_status, started_at, records_affected, error_message)
        return {
            "status": final_status,
            "records_affected": records_affected,
            "error_message": error_message,
            "steps": {"summary": False, "history": False, "news": False},
        }

    # If async is requested, offload history, news and log writing to a background thread
    if async_history_news:
        logger.info("[%s] Offloading history and news scraping to background thread.", symbol)
        thread = threading.Thread(
            target=_run_history_and_news,
            args=(symbol, ticker_obj, started_at, records_affected, error_parts)
        )
        thread.daemon = True
        thread.start()

        return {
            "status": "ASYNC_PENDING",
            "records_affected": records_affected,
            "error_message": None,
            "steps": {"summary": True, "history": "PENDING", "news": "PENDING"},
        }
    
    # Otherwise run synchronously
    return _run_history_and_news(symbol, ticker_obj, started_at, records_affected, error_parts)


def _run_history_and_news(symbol, ticker_obj, started_at, records_affected, error_parts):
    history_ok = False
    news_ok = False
    
    # ==============================================================
    # Step 2 — Historical OHLCV prices
    # ==============================================================
    try:
        logger.info("[%s] Step 2/3: Parsing historical prices …", symbol)
        history_records = parse_history(symbol)

        created_count = 0
        with transaction.atomic():
            for rec in history_records:
                _, created = HistoricalPrice.objects.update_or_create(
                    ticker=ticker_obj,
                    date=rec["date"],
                    defaults={
                        "open_price": rec["open_price"],
                        "high_price": rec["high_price"],
                        "low_price": rec["low_price"],
                        "close_price": rec["close_price"],
                        "volume": rec["volume"],
                    },
                )
                if created:
                    created_count += 1

        records_affected += created_count
        history_ok = True
        logger.info(
            "[%s] Step 2 OK — %d candles (%d new)", symbol, len(history_records), created_count
        )

    except Exception as exc:  # noqa: BLE001
        msg = f"History step failed: {exc}"
        error_parts.append(msg)
        logger.error("[%s] %s", symbol, msg, exc_info=True)

    # ==============================================================
    # Step 3 — News articles
    # ==============================================================
    try:
        logger.info("[%s] Step 3/3: Parsing news …", symbol)
        news_records = parse_news(symbol)

        created_count = 0
        with transaction.atomic():
            for rec in news_records:
                _, created = NewsArticle.objects.update_or_create(
                    url=rec["url"],
                    defaults={
                        "ticker": ticker_obj,
                        "title": rec["title"],
                        "source": rec["source"],
                        "published_at": rec["published_at"],
                    },
                )
                if created:
                    created_count += 1

        records_affected += created_count
        news_ok = True
        logger.info(
            "[%s] Step 3 OK — %d articles (%d new)", symbol, len(news_records), created_count
        )

    except Exception as exc:  # noqa: BLE001
        msg = f"News step failed: {exc}"
        error_parts.append(msg)
        logger.error("[%s] %s", symbol, msg, exc_info=True)

    # ==============================================================
    # Determine final status
    # ==============================================================
    if history_ok and news_ok:
        final_status = "SUCCESS"
    else:
        final_status = "PARTIAL"

    error_message = "; ".join(error_parts) if error_parts else None

    _write_scrape_log(ticker_obj, final_status, started_at, records_affected, error_message)

    result = {
        "status": final_status,
        "records_affected": records_affected,
        "error_message": error_message,
        "steps": {
            "summary": True,
            "history": history_ok,
            "news": news_ok,
        },
    }

    logger.info("[%s] Pipeline done: %s | records=%d", symbol, final_status, records_affected)
    logger.info("=" * 60)

    return result
