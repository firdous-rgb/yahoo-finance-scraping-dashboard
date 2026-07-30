"""
serializers.py
--------------
DRF serializers for the tickers app.

No business logic lives here — pure data transformation only.
"""

from rest_framework import serializers

from .models import HistoricalPrice, NewsArticle, Quote, ScrapeLog, Ticker


# ---------------------------------------------------------------------------
# Quote
# ---------------------------------------------------------------------------

class QuoteSerializer(serializers.ModelSerializer):
    """Full snapshot of a single Quote row."""

    class Meta:
        model = Quote
        fields = [
            "id",
            "ticker",
            "current_price",
            "change",
            "change_percent",
            "previous_close",
            "open_price",
            "days_low",
            "days_high",
            "week52_low",
            "week52_high",
            "volume",
            "market_cap",
            "pe_ratio",
            "eps",
            "scraped_at",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# Ticker — List view (compact)
# ---------------------------------------------------------------------------

class TickerListSerializer(serializers.ModelSerializer):
    """
    Compact ticker representation for list endpoints.
    Includes only core identity fields + the latest quote snapshot.
    """

    latest_quote = serializers.SerializerMethodField()

    class Meta:
        model = Ticker
        fields = [
            "id",
            "symbol",
            "company_name",
            "exchange",
            "currency",
            "sector",
            "industry",
            "last_scraped_at",
            "latest_quote",
        ]
        read_only_fields = fields

    def get_latest_quote(self, obj: Ticker):
        # Use prefetched attribute if available (avoids N+1)
        prefetched = getattr(obj, "_prefetched_quotes", None)
        if prefetched is not None:
            quote = prefetched[0] if prefetched else None
        else:
            quote = obj.quotes.order_by("-scraped_at").first()

        return QuoteSerializer(quote).data if quote else None


# ---------------------------------------------------------------------------
# Ticker — Detail view (full)
# ---------------------------------------------------------------------------

class TickerDetailSerializer(serializers.ModelSerializer):
    """
    Full ticker representation for detail / create endpoints.
    Includes all company metadata + the latest quote.
    """

    latest_quote = serializers.SerializerMethodField()

    class Meta:
        model = Ticker
        fields = [
            "id",
            "symbol",
            "company_name",
            "exchange",
            "currency",
            "sector",
            "industry",
            "website",
            "business_summary",
            "full_time_employees",
            "last_scraped_at",
            "latest_quote",
        ]
        read_only_fields = fields

    def get_latest_quote(self, obj: Ticker):
        quote = obj.quotes.order_by("-scraped_at").first()
        return QuoteSerializer(quote).data if quote else None


# ---------------------------------------------------------------------------
# Historical Price
# ---------------------------------------------------------------------------

class HistoricalPriceSerializer(serializers.ModelSerializer):
    """All OHLCV fields for a single daily candle."""

    class Meta:
        model = HistoricalPrice
        fields = [
            "id",
            "ticker",
            "date",
            "open_price",
            "high_price",
            "low_price",
            "close_price",
            "volume",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# News Article
# ---------------------------------------------------------------------------

class NewsArticleSerializer(serializers.ModelSerializer):
    """All fields of a single news article."""

    class Meta:
        model = NewsArticle
        fields = [
            "id",
            "ticker",
            "title",
            "url",
            "source",
            "published_at",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# Scrape Log
# ---------------------------------------------------------------------------

class ScrapeLogSerializer(serializers.ModelSerializer):
    """Full audit record of a scrape run."""

    ticker_symbol = serializers.CharField(
        source="ticker.symbol", read_only=True, allow_null=True
    )
    duration_seconds = serializers.SerializerMethodField()

    class Meta:
        model = ScrapeLog
        fields = [
            "id",
            "ticker",
            "ticker_symbol",
            "status",
            "started_at",
            "finished_at",
            "duration_seconds",
            "records_affected",
            "error_message",
        ]
        read_only_fields = fields

    def get_duration_seconds(self, obj: ScrapeLog) -> float | None:
        if obj.started_at and obj.finished_at:
            return round((obj.finished_at - obj.started_at).total_seconds(), 3)
        return None
