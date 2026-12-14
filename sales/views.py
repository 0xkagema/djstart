from django.shortcuts import render

from django.views.decorators.http import require_http_methods

@require_http_methods(["GET", "POST"])
def point_of_sale(request):
    return render(request, "sales/pos.html")


@require_http_methods(["GET", "POST"])
def invoices(request):
    return render(request, "sales/invoices.html")

@require_http_methods(["GET", "POST"])
def quotations(request):
    return render(request, "sales/quotations.html")

@require_http_methods(["GET", "POST"])
def returns_and_refunds(request):
    return render(request, "sales/returns_refunds.html")

@require_http_methods(["GET", "POST"])
def sales(request):
    return render(request, "sales/index.html")