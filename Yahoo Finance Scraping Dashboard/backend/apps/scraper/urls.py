from django.urls import path, include
from rest_framework.routers import DefaultRouter

# Scraper endpoints will be wired here in Step 2.
router = DefaultRouter()

urlpatterns = [
    path("", include(router.urls)),
]
