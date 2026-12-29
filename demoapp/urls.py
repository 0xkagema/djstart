from .views import count_widgets_view, error_view
from django.urls import path

urlpatterns = [
    path('count_widgets', count_widgets_view),
    path('error_view', error_view),
]