"""Root URL configuration for DukaZetu POS."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("i18n/", include("django.conf.urls.i18n")),
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("profile/", include("accs.urls")),
    path("", include("home.urls")),
    path("organizations/", include("organizations.urls")),
    path("shops/", include("shops.urls")),
    path("products/", include("products.urls")),
    path("inventory/", include("inventory.urls")),
    path("sales/", include("sales.urls")),
    path("customers/", include("customers.urls")),
    path("purchases/", include("purchases.urls")),
    path("payments/", include("payments.urls")),
    path("expenses/", include("expenses.urls")),
    path("reports/", include("reports.urls")),
    path("notifications/", include("notifications.urls")),
    path("audit-logs/", include("audit_logs.urls")),
]
