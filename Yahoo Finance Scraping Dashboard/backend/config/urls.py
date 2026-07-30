"""URL configuration for yahoo_finance_dashboard project."""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("apps.tickers.urls")),    # tickers + scrape-logs
    path("api/v1/scraper/", include("apps.scraper.urls")),  # scraper stubs (Step 4+)
]
