"""URL routing for the tickers app — all endpoints under /api/v1/."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ScrapeLogViewSet, TickerViewSet

router = DefaultRouter()

# /api/v1/tickers/            → TickerViewSet.list, .create
# /api/v1/tickers/{symbol}/   → TickerViewSet.retrieve
# /api/v1/tickers/{symbol}/history/ → TickerViewSet.history (action)
# /api/v1/tickers/{symbol}/news/    → TickerViewSet.news (action)
router.register(r"tickers", TickerViewSet, basename="ticker")

# /api/v1/scrape-logs/        → ScrapeLogViewSet.list
# /api/v1/scrape-logs/{id}/   → ScrapeLogViewSet.retrieve
router.register(r"scrape-logs", ScrapeLogViewSet, basename="scrapelog")

urlpatterns = [
    path("", include(router.urls)),
]
