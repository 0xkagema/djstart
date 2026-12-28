from django.urls import path

from . import views

app_name = "accs"

urlpatterns = [
    path("", views.profile, name="profile"),
]
