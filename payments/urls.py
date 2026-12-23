from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("", views.transactions, name="transactions"),
    path("methods/", views.methods, name="methods"),
    path("gateways/", views.gateways, name="gateways"),
    path("reconciliation/", views.reconciliation, name="reconciliation"),
]
