from django.urls import path

from . import views

app_name = "purchases"

urlpatterns = [
    path("", views.purchase_list, name="list"),
    path("orders/", views.orders, name="orders"),
    path("goods-received/", views.goods_received, name="goods_received"),
    path("suppliers/", views.suppliers, name="suppliers"),
]
