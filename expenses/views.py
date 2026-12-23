from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods

from config.mixins import render_page


@login_required
@require_http_methods(["GET"])
def expense_list(request):
    return render_page(request, "expenses/index.html")


@login_required
@require_http_methods(["GET"])
def categories(request):
    return render_page(request, "expenses/categories.html")
