"""
HTTP client with custom User-Agent, configurable timeout, and
exponential-backoff retry logic for 429 / 5xx / timeout errors.
"""

import logging
import time

import requests
from django.conf import settings

from .exceptions import ScrapeError

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DEFAULT_HEADERS: dict = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Connection": "keep-alive",
}

# HTTP status codes that warrant a retry
RETRYABLE_STATUS_CODES: frozenset = frozenset({429, 500, 502, 503, 504})


class ScraperHTTPClient:
    """
    Thin wrapper around ``requests.Session`` with:
    - Custom browser-like User-Agent
    - Configurable timeout (``SCRAPE_TIMEOUT`` setting)
    - Exponential-backoff retries (``SCRAPE_MAX_RETRIES`` setting) for
      rate-limit (429), server errors (5xx), and timeout exceptions.
    """

    def __init__(self) -> None:
        self.timeout: int = getattr(settings, "SCRAPE_TIMEOUT", 10)
        self.max_retries: int = getattr(settings, "SCRAPE_MAX_RETRIES", 3)
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get(self, url: str, **kwargs) -> requests.Response:
        """
        Perform an HTTP GET with automatic retries.

        Raises
        ------
        ScrapeError
            If all retry attempts are exhausted.
        """
        delay = 1  # seconds; doubles after every failed attempt
        last_exc: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.session.get(url, timeout=self.timeout, **kwargs)

                if response.status_code in RETRYABLE_STATUS_CODES:
                    logger.warning(
                        "[attempt %d/%d] HTTP %s from %s — retrying in %ds",
                        attempt, self.max_retries, response.status_code, url, delay,
                    )
                    time.sleep(delay)
                    delay *= 2
                    continue

                response.raise_for_status()
                return response

            except requests.exceptions.Timeout as exc:
                last_exc = exc
                logger.warning(
                    "[attempt %d/%d] Timeout for %s — retrying in %ds",
                    attempt, self.max_retries, url, delay,
                )

            except requests.exceptions.RequestException as exc:
                last_exc = exc
                logger.warning(
                    "[attempt %d/%d] RequestException for %s: %s",
                    attempt, self.max_retries, url, exc,
                )

            if attempt < self.max_retries:
                time.sleep(delay)
                delay *= 2

        raise ScrapeError(
            f"All {self.max_retries} HTTP attempt(s) failed for {url}"
        ) from last_exc
