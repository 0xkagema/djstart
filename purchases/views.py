from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods

from config.mixins import render_page


@login_required
@require_http_methods(["GET"])
def purchase_list(request):
    return render_page(request, "purchases/index.html")


@login_required
@require_http_methods(["GET"])
def orders(request):
    return render_page(request, "purchases/orders.html")


@login_required
@require_http_methods(["GET"])
def goods_received(request):
    return render_page(request, "purchases/goods_received.html")


@login_required
@require_http_methods(["GET"])
def suppliers(request):
    return render_page(request, "purchases/suppliers.html")
