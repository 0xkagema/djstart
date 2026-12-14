from django.urls import path
from .views import shops_list, create_shop, shop_detail

app_name = "shops"

urlpatterns = [
    path("", shops_list, name="shops_list"),
    path("new/", create_shop, name="create_shop"),
    path("<uuid:shop_id>/", shop_detail, name="shop_detail"),
]
