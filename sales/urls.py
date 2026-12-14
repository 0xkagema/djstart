from .views import *
from  django.urls import path
app_name = "sales"
urlpatterns = [
    path('invoices/', invoices, name="invoices"),
    path("quotations/", quotations, name="quotations"),
    path("pos/", point_of_sale, name="point_of_sale"),
    path("returns-refunds/", returns_and_refunds, name="returns_and_refunds"),
    path("", sales, name="list"),
]