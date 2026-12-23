from django.urls import path

from . import views

app_name = "customers"

urlpatterns = [
    path("", views.customer_list, name="list"),
    path("groups/", views.customer_groups, name="groups"),
    path("credit-accounts/", views.credit_accounts, name="credit_accounts"),
]
