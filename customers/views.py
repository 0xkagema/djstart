from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods

from config.mixins import render_page


@login_required
@require_http_methods(["GET"])
def customer_list(request):
    return render_page(request, "customers/index.html")


@login_required
@require_http_methods(["GET"])
def customer_groups(request):
    return render_page(request, "customers/groups.html")


@login_required
@require_http_methods(["GET"])
def credit_accounts(request):
    return render_page(request, "customers/credit_accounts.html")
