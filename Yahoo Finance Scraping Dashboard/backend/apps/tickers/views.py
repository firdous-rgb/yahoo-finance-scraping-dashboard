"""
views.py
--------
DRF ViewSets for all ticker-related API endpoints.

All endpoints live under /api/v1/.

Endpoints
---------
  GET  /api/v1/tickers/                        TickerViewSet.list
  POST /api/v1/tickers/                        TickerViewSet.create
  GET  /api/v1/tickers/{symbol}/               TickerViewSet.retrieve
  GET  /api/v1/tickers/{symbol}/history/       TickerViewSet.history
  GET  /api/v1/tickers/{symbol}/news/          TickerViewSet.news
  GET  /api/v1/scrape-logs/                    ScrapeLogViewSet.list

Zero business logic lives in this file — scraping is delegated entirely to
``apps.scraper.pipeline.run_scrape``.
"""

import logging

from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.scraper.exceptions import InvalidTickerError
from apps.scraper.pipeline import run_scrape

from .models import HistoricalPrice, NewsArticle, Quote, ScrapeLog, Ticker
from .serializers import (
    HistoricalPriceSerializer,
    NewsArticleSerializer,
    ScrapeLogSerializer,
    TickerDetailSerializer,
    TickerListSerializer,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Ticker ViewSet
# ---------------------------------------------------------------------------

class TickerViewSet(viewsets.GenericViewSet):
    """
    Handles all /api/v1/tickers/ endpoints.

    Uses ``symbol`` as the URL lookup field (instead of ``pk``) so that
    clients can use human-readable URLs like /api/v1/tickers/AAPL/.
    Symbols containing dots (INFY.NS) are matched by the custom regex in urls.py.
    """

    lookup_field = "symbol"
    lookup_value_regex = r"[A-Za-z0-9._^-]+"  # support dots in symbols

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["symbol", "company_name"]
    ordering_fields = ["symbol", "company_name", "last_scraped_at"]
    ordering = ["symbol"]

    # ------------------------------------------------------------------
    # Queryset helpers
    # ------------------------------------------------------------------

    def get_queryset(self):
        """Return ticker queryset optimised per action."""
        if self.action == "list":
            # Prefetch quotes ordered newest-first; serializer reads [0]
            return Ticker.objects.prefetch_related(
                Prefetch(
                    "quotes",
                    queryset=Quote.objects.order_by("-scraped_at"),
                    to_attr="_prefetched_quotes",
                )
            )
        return Ticker.objects.all()

    def get_serializer_class(self):
        if self.action == "list":
            return TickerListSerializer
        return TickerDetailSerializer

    def get_object(self):
        """Lookup by symbol (case-insensitive)."""
        symbol = self.kwargs.get(self.lookup_field, "").upper()
        queryset = self.filter_queryset(self.get_queryset())
        obj = get_object_or_404(queryset, symbol=symbol)
        self.check_object_permissions(self.request, obj)
        return obj

    # ------------------------------------------------------------------
    # GET /api/v1/tickers/
    # ------------------------------------------------------------------

    def list(self, request):
        """
        Return all tracked tickers with their latest quote.

        Query params
        ------------
        ``?search=``    Filter by symbol or company_name (partial, case-insensitive).
        ``?ordering=``  One of: symbol, company_name, last_scraped_at.
        ``?page=``      Standard page number (page size set in settings).
        """
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = TickerListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = TickerListSerializer(queryset, many=True)
        return Response(serializer.data)

    # ------------------------------------------------------------------
    # GET /api/v1/tickers/{symbol}/
    # ------------------------------------------------------------------

    def retrieve(self, request, symbol=None):
        """Return full company info + latest quote for a single ticker."""
        ticker = self.get_object()
        serializer = TickerDetailSerializer(ticker)
        return Response(serializer.data)

    # ------------------------------------------------------------------
    # POST /api/v1/tickers/
    # ------------------------------------------------------------------

    def create(self, request):
        """
        Add a new ticker by triggering the scraper pipeline.

        Request body
        ------------
        ``{"symbol": "NFLX"}``

        Responses
        ---------
        201 Created       — New ticker scraped and persisted.
        200 OK            — Ticker already tracked; re-scraped and updated.
        400 Bad Request   — Missing or empty symbol field.
        422 Unprocessable — Invalid / delisted ticker symbol.
        500 Server Error  — Unexpected pipeline failure (logged server-side).
        """
        symbol = request.data.get("symbol", "").strip().upper()

        if not symbol:
            return Response(
                {"detail": "The 'symbol' field is required and must not be empty."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        already_exists = Ticker.objects.filter(symbol=symbol).exists()

        logger.info("POST /api/v1/tickers/ — scraping %s (exists=%s)", symbol, already_exists)

        try:
            run_scrape(symbol, async_history_news=True)
        except InvalidTickerError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("Unexpected pipeline error for %s: %s", symbol, exc, exc_info=True)
            return Response(
                {"detail": f"Scrape pipeline failed unexpectedly: {exc}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        ticker = Ticker.objects.get(symbol=symbol)
        serializer = TickerDetailSerializer(ticker)
        response_status = status.HTTP_200_OK if already_exists else status.HTTP_201_CREATED
        return Response(serializer.data, status=response_status)

    # ------------------------------------------------------------------
    # GET /api/v1/tickers/{symbol}/history/
    # ------------------------------------------------------------------

    @action(detail=True, methods=["get"], url_path="history")
    def history(self, request, symbol=None):
        """
        Return daily OHLCV candles for the given ticker.

        Query params
        ------------
        ``?start_date=YYYY-MM-DD``  Filter candles on or after this date.
        ``?end_date=YYYY-MM-DD``    Filter candles on or before this date.
        ``?page=``                  Standard pagination.
        """
        ticker = self.get_object()
        qs = HistoricalPrice.objects.filter(ticker=ticker).order_by("-date")

        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")

        if start_date:
            try:
                qs = qs.filter(date__gte=start_date)
            except Exception:
                return Response(
                    {"detail": "Invalid start_date format — expected YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        if end_date:
            try:
                qs = qs.filter(date__lte=end_date)
            except Exception:
                return Response(
                    {"detail": "Invalid end_date format — expected YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(HistoricalPriceSerializer(page, many=True).data)

        return Response(HistoricalPriceSerializer(qs, many=True).data)

    # ------------------------------------------------------------------
    # GET /api/v1/tickers/{symbol}/news/
    # ------------------------------------------------------------------

    @action(detail=True, methods=["get"], url_path="news")
    def news(self, request, symbol=None):
        """Return paginated news articles for the given ticker."""
        ticker = self.get_object()
        qs = NewsArticle.objects.filter(ticker=ticker).order_by("-id")

        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(NewsArticleSerializer(page, many=True).data)

        return Response(NewsArticleSerializer(qs, many=True).data)


# ---------------------------------------------------------------------------
# ScrapeLog ViewSet  (read-only)
# ---------------------------------------------------------------------------

class ScrapeLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/v1/scrape-logs/        — List recent scrape logs.
    GET /api/v1/scrape-logs/{id}/   — Retrieve a single log entry.

    Query params
    ------------
    ``?status=SUCCESS|PARTIAL|FAILED``   Filter by status.
    ``?ticker=AAPL``                     Filter by ticker symbol.
    """

    serializer_class = ScrapeLogSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["started_at", "status"]
    ordering = ["-started_at"]

    def get_queryset(self):
        qs = ScrapeLog.objects.select_related("ticker").order_by("-started_at")

        status_filter = self.request.query_params.get("status", "").upper()
        ticker_filter = self.request.query_params.get("ticker", "").upper()

        if status_filter:
            qs = qs.filter(status=status_filter)
        if ticker_filter:
            qs = qs.filter(ticker__symbol=ticker_filter)

        return qs
