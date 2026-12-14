"""Demo URL configuration."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Language switching for the topbar dropdown (set_language).
    path("i18n/", include("django.conf.urls.i18n")),
    # AdminLTE-themed django.contrib.admin (Phase 1 — Django-native).
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),  # AdminLTE-themed allauth pages
    path("home/", include("home.urls")),
    # shops app
    path("shops/", include("shops.urls")),
    path("sales/", include("sales.urls")),
    path("customers/", include("customers.urls")),
]
