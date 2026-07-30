"""
Custom exceptions for the scraper engine.
"""


class InvalidTickerError(Exception):
    """
    Raised when a ticker symbol is invalid, delisted, or returns no data
    from Yahoo Finance. This is a hard stop — no data can be saved.
    """


class ScrapeError(Exception):
    """
    Raised when an HTTP request or yfinance API call fails after all retries.
    """


class ParsingError(Exception):
    """
    Raised when raw scraped data cannot be parsed into the expected schema.
    """
