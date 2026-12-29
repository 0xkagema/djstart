from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.request import Request
from .tasks import count_widgets, error_task

@api_view(["POST"])
def count_widgets_view(request: Request):
    count_widgets.delay()
    return Response({
        "status": "success",
    })

@api_view(["POST"])
def error_view(request: Request):
    error_task.delay()
    return Response({
        "status": "success",
    })