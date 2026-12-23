from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import DecimalField, Sum, Value
from django.db.models.functions import Coalesce
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django_tables2 import RequestConfig

from config.mixins import get_active_tenant_context, htmx_redirect, render_page

from .filters import ShopProductFilter, StockMovementFilter
from .forms import ShopProductForm, StockAdjustmentForm
from .models import ShopProduct, StockMovement
from .tables import ShopProductTable, StockMovementTable


def _annotated_shop_products(shop):
    if not shop:
        return ShopProduct.objects.none()
    return (
        ShopProduct.objects.filter(shop=shop, deleted_at__isnull=True)
        .select_related("product", "shop")
        .annotate(
            stock_qty=Coalesce(
                Sum("stockmovement__quantity"),
                Value(0, output_field=DecimalField(max_digits=12, decimal_places=3)),
            )
        )
        .order_by("product__name")
    )


@login_required
@require_http_methods(["GET", "POST"])
def overview(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    shop = tenant["current_shop"]

    form = ShopProductForm(request.POST or None, organization=org,)
    if request.method == "POST" and shop and form.is_valid():
        sp, created = ShopProduct.objects.update_or_create(
            shop=shop,
            product=form.cleaned_data["product"],
            defaults={
                "selling_price": form.cleaned_data["selling_price"],
                "cost_price": form.cleaned_data["cost_price"],
                "is_available": form.cleaned_data["is_available"],
            },
        )
        verb = "assigned to" if created else "updated for"
        messages.success(request, f'"{sp.product.name}" {verb} {shop.name}.')
        return htmx_redirect(request, reverse("inventory:overview"))

    qs = _annotated_shop_products(shop)
    inv_filter = ShopProductFilter(request.GET, queryset=qs)
    table = ShopProductTable(inv_filter.qs)
    RequestConfig(request, paginate={"per_page": 20}).configure(table)

    partial = (
        "partials/table_container.html"
        if getattr(request, "htmx", None) and request.htmx.target == "table-container"
        else None
    )
    return render_page(
        request,
        "inventory/overview.html",
        {
            "table": table,
            "filter": inv_filter,
            "form": form,
            "total_items": qs.count(),
            "low_stock_count": qs.filter(stock_qty__lte=5).count(),
            "available_count": qs.filter(is_available=True).count(),
        },
        partial_template=partial,
    )


@login_required
@require_http_methods(["GET"])
def movements(request):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    qs = (
        StockMovement.objects.filter(shop_product__shop=shop, deleted_at__isnull=True)
        .select_related("shop_product__product", "created_by")
        .order_by("-created_at")
        if shop
        else StockMovement.objects.none()
    )
    mv_filter = StockMovementFilter(request.GET, queryset=qs)
    table = StockMovementTable(mv_filter.qs)
    RequestConfig(request, paginate={"per_page": 25}).configure(table)

    partial = (
        "partials/table_container.html"
        if getattr(request, "htmx", None) and request.htmx.target == "table-container"
        else None
    )
    return render_page(
        request,
        "inventory/movements.html",
        {"table": table, "filter": mv_filter},
        partial_template=partial,
    )


@login_required
@require_http_methods(["GET", "POST"])
def adjustments(request):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    form = StockAdjustmentForm(request.POST or None, shop=shop)

    if request.method == "POST" and shop and form.is_valid():
        with transaction.atomic():
            movement = form.save(commit=False)
            movement.created_by = request.user
            movement.save()
        messages.success(request, f"Stock movement recorded ({movement.quantity}).")
        return htmx_redirect(request, reverse("inventory:movements"))

    recent = (
        StockMovement.objects.filter(shop_product__shop=shop, deleted_at__isnull=True)
        .select_related("shop_product__product", "created_by")
        .order_by("-created_at")[:10]
        if shop
        else StockMovement.objects.none()
    )
    return render_page(
        request,
        "inventory/adjustments.html",
        {"form": form, "recent": recent},
    )


@login_required
@require_http_methods(["GET"])
def transfers(request):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    qs = (
        StockMovement.objects.filter(
            shop_product__shop=shop,
            movement_type__in=[
                StockMovement.MovementType.TRANSFER_IN,
                StockMovement.MovementType.TRANSFER_OUT,
            ],
            deleted_at__isnull=True,
        )
        .select_related("shop_product__product", "created_by")
        .order_by("-created_at")
        if shop
        else StockMovement.objects.none()
    )
    table = StockMovementTable(qs)
    RequestConfig(request, paginate={"per_page": 20}).configure(table)
    return render_page(request, "inventory/transfers.html", {"table": table})


@login_required
@require_http_methods(["GET"])
def low_stock(request):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    qs = _annotated_shop_products(shop).filter(stock_qty__lte=5)
    table = ShopProductTable(qs)
    RequestConfig(request, paginate={"per_page": 20}).configure(table)
    return render_page(request, "inventory/low_stock.html", {"table": table, "low_count": qs.count()})
