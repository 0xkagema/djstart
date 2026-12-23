from django.urls import path

from . import views

app_name = "accs"

urlpatterns = [
    path("profile/", views.profile, name="profile"),
]
