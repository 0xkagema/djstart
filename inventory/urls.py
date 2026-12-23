from django.urls import path

from . import views

app_name = "inventory"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("movements/", views.movements, name="movements"),
    path("adjustments/", views.adjustments, name="adjustments"),
    path("transfers/", views.transfers, name="transfers"),
    path("low-stock/", views.low_stock, name="low_stock"),
]
