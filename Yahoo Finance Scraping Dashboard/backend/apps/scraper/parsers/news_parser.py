"""
news_parser.py
--------------
Extracts recent news articles for a ticker via yfinance. Handles both the
legacy flat dict format and the nested yfinance ≥ 1.x content format.
Returns a plain list of dicts — no Django model imports.

Raises
------
ScrapeError
    When yfinance raises an unexpected exception.
"""

import logging

import yfinance as yf

from ..exceptions import ScrapeError

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Format-agnostic field extractors
# ---------------------------------------------------------------------------

def _extract_url(item: dict) -> str:
    """
    Try multiple locations where yfinance may store the article URL,
    depending on version.
    """
    # yfinance >= 1.x nested format
    content = item.get("content") or {}
    if isinstance(content, dict):
        for key in ("canonicalUrl", "clickThroughUrl"):
            url_obj = content.get(key)
            if isinstance(url_obj, dict) and url_obj.get("url"):
                return url_obj["url"]

    # Legacy flat format
    for key in ("link", "url"):
        if item.get(key):
            return item[key]

    return ""


def _extract_title(item: dict) -> str:
    content = item.get("content") or {}
    if isinstance(content, dict) and content.get("title"):
        return content["title"]
    return item.get("title") or item.get("headline") or ""


def _extract_source(item: dict) -> str:
    content = item.get("content") or {}
    if isinstance(content, dict):
        provider = content.get("provider") or {}
        if isinstance(provider, dict) and provider.get("displayName"):
            return provider["displayName"]

    # Legacy flat format
    return item.get("publisher") or item.get("source") or ""


def _extract_published_at(item: dict) -> str | None:
    content = item.get("content") or {}
    if isinstance(content, dict) and content.get("pubDate"):
        return str(content["pubDate"])

    # Legacy: Unix timestamp integer
    ts = item.get("providerPublishTime") or item.get("publishedAt") or item.get("pubDate")
    return str(ts) if ts is not None else None


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def parse_news(symbol: str) -> list[dict]:
    """
    Fetch recent news articles for *symbol* via yfinance.

    Returns
    -------
    list[dict]
        Each dict contains: ``title``, ``url``, ``source``, ``published_at``.
        Items without a URL are silently skipped (a URL is our dedup key).

    Raises
    ------
    ScrapeError
        When the yfinance API call itself fails.
    """
    logger.info("[%s] Fetching news via yfinance …", symbol)

    try:
        yf_ticker = yf.Ticker(symbol)
        raw_news = yf_ticker.news or []
    except Exception as exc:
        raise ScrapeError(
            f"yfinance.Ticker('{symbol}').news raised: {exc}"
        ) from exc

    if not raw_news:
        logger.warning("[%s] No news articles returned", symbol)
        return []

    records: list[dict] = []
    seen_urls: set[str] = set()

    for item in raw_news:
        try:
            url = _extract_url(item)
            if not url:
                logger.debug("[%s] News item has no URL, skipping: %s", symbol, item)
                continue

            # De-duplicate within this batch (DB layer handles cross-run dedup)
            if url in seen_urls:
                continue
            seen_urls.add(url)

            records.append({
                "title": _extract_title(item),
                "url": url,
                "source": _extract_source(item),
                "published_at": _extract_published_at(item),
            })

        except Exception as exc:  # noqa: BLE001
            logger.warning("[%s] Skipping malformed news item: %s", symbol, exc)
            continue

    logger.info("[%s] Parsed %d news articles", symbol, len(records))
    return records
