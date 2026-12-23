from django.urls import path

from . import views

app_name = "sales"

urlpatterns = [
    path("", views.sales, name="list"),
    path("pos/", views.point_of_sale, name="point_of_sale"),
    path("pos/cart/add/<int:shop_product_id>/", views.pos_cart_add, name="pos_cart_add"),
    path("pos/cart/update/<int:shop_product_id>/", views.pos_cart_update, name="pos_cart_update"),
    path("pos/cart/clear/", views.pos_cart_clear, name="pos_cart_clear"),
    path("pos/checkout/", views.pos_checkout, name="pos_checkout"),
    path("invoices/", views.invoices, name="invoices"),
    path("quotations/", views.quotations, name="quotations"),
    path("returns-refunds/", views.returns_and_refunds, name="returns_and_refunds"),
    path("<int:pk>/", views.sale_detail, name="detail"),
]
