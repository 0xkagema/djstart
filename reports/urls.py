from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("sales/", views.sales_report, name="sales"),
    path("inventory/", views.inventory_report, name="inventory"),
    path("purchases/", views.purchases_report, name="purchases"),
    path("financial/", views.financial_report, name="financial"),
    path("tax/", views.tax_report, name="tax"),
]
