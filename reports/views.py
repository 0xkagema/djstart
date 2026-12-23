from django.contrib.auth.decorators import login_required
from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.functions import Coalesce
from django.views.decorators.http import require_http_methods

from config.mixins import get_active_tenant_context, render_page
from inventory.models import ShopProduct
from sales.models import Sale


@login_required
@require_http_methods(["GET"])
def sales_report(request):
    tenant = get_active_tenant_context(request)
    qs = Sale.objects.filter(shop__in=tenant["shops"], deleted_at__isnull=True)
    if tenant["current_shop"]:
        qs = qs.filter(shop=tenant["current_shop"])
    summary = qs.aggregate(
        count=Count("id"),
        subtotal=Coalesce(Sum("subtotal"), Value(0, output_field=DecimalField(max_digits=12, decimal_places=2))),
        tax=Coalesce(Sum("tax_amount"), Value(0, output_field=DecimalField(max_digits=12, decimal_places=2))),
        total=Coalesce(Sum("total"), Value(0, output_field=DecimalField(max_digits=12, decimal_places=2))),
    )
    return render_page(request, "reports/sales.html", {"summary": summary})


@login_required
@require_http_methods(["GET"])
def inventory_report(request):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    items = (
        ShopProduct.objects.filter(shop=shop, deleted_at__isnull=True)
        .select_related("product")
        .annotate(
            stock_qty=Coalesce(
                Sum("stockmovement__quantity"),
                Value(0, output_field=DecimalField(max_digits=12, decimal_places=3)),
            )
        )
        .order_by("product__name")
        if shop
        else ShopProduct.objects.none()
    )
    return render_page(
        request,
        "reports/inventory.html",
        {
            "items": items,
            "total_skus": items.count(),
            "low_stock_count": items.filter(stock_qty__lte=5).count(),
        },
    )


@login_required
@require_http_methods(["GET"])
def purchases_report(request):
    return render_page(request, "reports/purchases.html")


@login_required
@require_http_methods(["GET"])
def financial_report(request):
    tenant = get_active_tenant_context(request)
    qs = Sale.objects.filter(shop__in=tenant["shops"], deleted_at__isnull=True)
    if tenant["current_shop"]:
        qs = qs.filter(shop=tenant["current_shop"])
    revenue = qs.aggregate(
        total=Coalesce(Sum("total"), Value(0, output_field=DecimalField(max_digits=12, decimal_places=2)))
    )["total"]
    return render_page(request, "reports/financial.html", {"revenue": revenue})


@login_required
@require_http_methods(["GET"])
def tax_report(request):
    tenant = get_active_tenant_context(request)
    qs = Sale.objects.filter(shop__in=tenant["shops"], deleted_at__isnull=True)
    if tenant["current_shop"]:
        qs = qs.filter(shop=tenant["current_shop"])
    tax_summary = qs.aggregate(
        taxable_subtotal=Coalesce(Sum("subtotal"), Value(0, output_field=DecimalField(max_digits=12, decimal_places=2))),
        tax_collected=Coalesce(Sum("tax_amount"), Value(0, output_field=DecimalField(max_digits=12, decimal_places=2))),
    )
    return render_page(request, "reports/tax.html", {"tax_summary": tax_summary})
