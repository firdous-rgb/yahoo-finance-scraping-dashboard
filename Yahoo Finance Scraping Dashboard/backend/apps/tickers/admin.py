from django.contrib import admin

from .models import HistoricalPrice, NewsArticle, Quote, ScrapeLog, Ticker


@admin.register(Ticker)
class TickerAdmin(admin.ModelAdmin):
    list_display = ("symbol", "company_name", "exchange", "sector", "last_scraped_at")
    search_fields = ("symbol", "company_name")
    list_filter = ("exchange", "sector")
    ordering = ("symbol",)


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = (
        "ticker",
        "current_price",
        "change",
        "change_percent",
        "market_cap",
        "scraped_at",
    )
    search_fields = ("ticker__symbol",)
    list_filter = ("scraped_at",)
    ordering = ("-scraped_at",)


@admin.register(HistoricalPrice)
class HistoricalPriceAdmin(admin.ModelAdmin):
    list_display = ("ticker", "date", "open_price", "high_price", "low_price", "close_price", "volume")
    search_fields = ("ticker__symbol",)
    list_filter = ("date",)
    ordering = ("-date",)


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ("ticker", "title", "source", "published_at")
    search_fields = ("ticker__symbol", "title", "source")
    ordering = ("-id",)


@admin.register(ScrapeLog)
class ScrapeLogAdmin(admin.ModelAdmin):
    list_display = ("ticker", "status", "records_affected", "started_at", "finished_at")
    search_fields = ("ticker__symbol",)
    list_filter = ("status",)
    ordering = ("-started_at",)
