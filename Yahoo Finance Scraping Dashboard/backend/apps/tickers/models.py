from django.db import models


class Ticker(models.Model):
    """Represents a financial instrument tracked in the dashboard."""

    symbol = models.CharField(max_length=20, unique=True)
    company_name = models.CharField(max_length=255)
    exchange = models.CharField(max_length=100, blank=True)
    currency = models.CharField(max_length=10, blank=True)
    sector = models.CharField(max_length=100, blank=True)
    industry = models.CharField(max_length=100, blank=True)
    website = models.URLField(null=True, blank=True)
    business_summary = models.TextField(blank=True)
    full_time_employees = models.IntegerField(null=True, blank=True)
    last_scraped_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["symbol"]
        verbose_name = "Ticker"
        verbose_name_plural = "Tickers"

    def __str__(self):
        return f"{self.symbol} — {self.company_name}"


class Quote(models.Model):
    """A single price snapshot for a ticker, recorded at scrape time."""

    ticker = models.ForeignKey(
        Ticker, on_delete=models.CASCADE, related_name="quotes"
    )
    current_price = models.DecimalField(max_digits=18, decimal_places=4)
    change = models.DecimalField(max_digits=18, decimal_places=4)
    change_percent = models.DecimalField(max_digits=10, decimal_places=4)
    previous_close = models.DecimalField(max_digits=18, decimal_places=4)
    open_price = models.DecimalField(max_digits=18, decimal_places=4)
    days_low = models.DecimalField(max_digits=18, decimal_places=4)
    days_high = models.DecimalField(max_digits=18, decimal_places=4)
    week52_low = models.DecimalField(max_digits=18, decimal_places=4)
    week52_high = models.DecimalField(max_digits=18, decimal_places=4)
    volume = models.BigIntegerField()
    market_cap = models.BigIntegerField()
    pe_ratio = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    eps = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    scraped_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-scraped_at"]
        verbose_name = "Quote"
        verbose_name_plural = "Quotes"

    def __str__(self):
        return f"{self.ticker.symbol} @ {self.current_price} ({self.scraped_at:%Y-%m-%d %H:%M})"


class HistoricalPrice(models.Model):
    """Daily OHLCV candle for a ticker."""

    ticker = models.ForeignKey(
        Ticker, on_delete=models.CASCADE, related_name="historical_prices"
    )
    date = models.DateField()
    open_price = models.DecimalField(max_digits=18, decimal_places=4)
    high_price = models.DecimalField(max_digits=18, decimal_places=4)
    low_price = models.DecimalField(max_digits=18, decimal_places=4)
    close_price = models.DecimalField(max_digits=18, decimal_places=4)
    volume = models.BigIntegerField()

    class Meta:
        ordering = ["-date"]
        verbose_name = "Historical Price"
        verbose_name_plural = "Historical Prices"
        constraints = [
            models.UniqueConstraint(
                fields=["ticker", "date"], name="unique_ticker_date"
            )
        ]

    def __str__(self):
        return f"{self.ticker.symbol} {self.date} | C={self.close_price}"


class NewsArticle(models.Model):
    """A news article linked to a ticker."""

    ticker = models.ForeignKey(
        Ticker, on_delete=models.CASCADE, related_name="news_articles"
    )
    title = models.CharField(max_length=500)
    url = models.URLField(unique=True)
    source = models.CharField(max_length=200, blank=True)
    published_at = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        ordering = ["-id"]
        verbose_name = "News Article"
        verbose_name_plural = "News Articles"

    def __str__(self):
        return f"[{self.ticker.symbol}] {self.title[:80]}"


class ScrapeLog(models.Model):
    """Audit log of every scrape operation."""

    STATUS_CHOICES = [
        ("SUCCESS", "Success"),
        ("PARTIAL", "Partial"),
        ("FAILED", "Failed"),
    ]

    ticker = models.ForeignKey(
        Ticker,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="scrape_logs",
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    started_at = models.DateTimeField()
    finished_at = models.DateTimeField()
    records_affected = models.IntegerField(default=0)
    error_message = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]
        verbose_name = "Scrape Log"
        verbose_name_plural = "Scrape Logs"

    def __str__(self):
        ticker_label = self.ticker.symbol if self.ticker else "ALL"
        return f"[{self.status}] {ticker_label} {self.started_at:%Y-%m-%d %H:%M}"
