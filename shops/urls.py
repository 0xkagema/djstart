from django.urls import path

from .views import (
    create_shop,
    document_settings,
    edit_shop,
    shop_detail,
    shops_list,
    switch_shop,
)

app_name = "shops"

urlpatterns = [
    path("", shops_list, name="shops_list"),
    path("new/", create_shop, name="create_shop"),
    path("switch/", switch_shop, name="switch_shop"),
    path("document-settings/", document_settings, name="document_settings"),
    path("<uuid:shop_id>/", shop_detail, name="shop_detail"),
    path("<uuid:shop_id>/edit/", edit_shop, name="edit_shop"),
    path("<uuid:shop_id>/document-settings/", document_settings, name="shop_document_settings"),
]
