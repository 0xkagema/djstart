from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import DecimalField, Q, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django_tables2 import RequestConfig

from config.mixins import attach_toast, get_active_tenant_context, htmx_redirect, render_page
from inventory.models import ShopProduct, StockMovement

from .filters import SaleFilter
from .models import Sale, SaleItem
from .tables import SaleTable

POS_CART_SESSION_KEY = "dz_pos_cart"


def _get_cart_state(request, shop):
    raw_cart = request.session.get(POS_CART_SESSION_KEY, {})
    shop_key = str(shop.id) if shop else ""
    entries = raw_cart.get(shop_key, {}) if shop_key else {}

    items = []
    subtotal = Decimal("0.00")
    if shop and entries:
        sp_map = {
            str(sp.id): sp
            for sp in ShopProduct.objects.filter(
                shop=shop,
                id__in=[int(k) for k in entries.keys() if k.isdigit()],
                deleted_at__isnull=True,
            ).select_related("product")
        }
        for key, qty_str in entries.items():
            sp = sp_map.get(key)
            if not sp:
                continue
            try:
                qty = Decimal(str(qty_str))
            except (InvalidOperation, ValueError):
                qty = Decimal("1")
            if qty <= 0:
                continue
            line_total = (sp.selling_price * qty).quantize(Decimal("0.01"))
            subtotal += line_total
            items.append(
                {
                    "shop_product": sp,
                    "quantity": qty,
                    "unit_price": sp.selling_price,
                    "line_total": line_total,
                }
            )

    tax_rate = Decimal("0.00")
    if shop and shop.org.extra_fields:
        tax_cfg = shop.org.extra_fields.get("tax") or {}
        if tax_cfg.get("tax_enabled") and tax_cfg.get("default_tax_rate"):
            try:
                tax_rate = Decimal(str(tax_cfg["default_tax_rate"])) / Decimal("100")
            except (InvalidOperation, ValueError):
                tax_rate = Decimal("0.00")

    tax_amount = (subtotal * tax_rate).quantize(Decimal("0.01"))
    total = subtotal + tax_amount
    return {
        "cart_items": items,
        "subtotal": subtotal,
        "tax_rate_pct": (tax_rate * Decimal("100")).quantize(Decimal("0.01")),
        "tax_amount": tax_amount,
        "total": total,
    }


def _save_cart_entries(request, shop, entries):
    raw_cart = dict(request.session.get(POS_CART_SESSION_KEY, {}))
    raw_cart[str(shop.id)] = entries
    request.session[POS_CART_SESSION_KEY] = raw_cart
    request.session.modified = True


def _pos_products_qs(shop, query=""):
    if not shop:
        return ShopProduct.objects.none()
    qs = (
        ShopProduct.objects.filter(
            shop=shop,
            is_available=True,
            product__is_active=True,
            deleted_at__isnull=True,
        )
        .select_related("product", "product__category")
        .annotate(
            stock_qty=Coalesce(
                Sum("stockmovement__quantity"),
                Value(0, output_field=DecimalField(max_digits=12, decimal_places=3)),
            )
        )
        .order_by("product__name")
    )
    if query:
        qs = qs.filter(
            Q(product__name__icontains=query)
            | Q(product__sku__icontains=query)
            | Q(product__barcode__icontains=query)
        )
    return qs[:40]


@login_required
@require_http_methods(["GET"])
def point_of_sale(request):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    query = request.GET.get("q", "").strip()
    products = _pos_products_qs(shop, query)
    cart_ctx = _get_cart_state(request, shop)

    partial = (
        "sales/partials/pos_products.html"
        if getattr(request, "htmx", None) and request.htmx.target == "pos-products"
        else None
    )
    return render_page(
        request,
        "sales/pos.html",
        {"products": products, "query": query, **cart_ctx},
        partial_template=partial,
    )


@login_required
@require_http_methods(["POST"])
def pos_cart_add(request, shop_product_id):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    if not shop:
        return htmx_redirect(request, reverse("sales:point_of_sale"))

    sp = get_object_or_404(ShopProduct, id=shop_product_id, shop=shop, is_available=True, deleted_at__isnull=True)
    raw_cart = request.session.get(POS_CART_SESSION_KEY, {})
    entries = dict(raw_cart.get(str(shop.id), {}))
    key = str(sp.id)
    current = Decimal(str(entries.get(key, "0")))
    entries[key] = str(current + Decimal("1"))
    _save_cart_entries(request, shop, entries)

    cart_ctx = _get_cart_state(request, shop)
    response = render_page(
        request,
        "sales/partials/pos_cart.html",
        cart_ctx,
        partial_template="sales/partials/pos_cart.html",
    )
    return attach_toast(response, f"Added {sp.product.name} to cart.", "success")


@login_required
@require_http_methods(["POST"])
def pos_cart_update(request, shop_product_id):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    if not shop:
        return htmx_redirect(request, reverse("sales:point_of_sale"))

    raw_cart = request.session.get(POS_CART_SESSION_KEY, {})
    entries = dict(raw_cart.get(str(shop.id), {}))
    key = str(shop_product_id)
    action = request.POST.get("action", "")
    qty_raw = request.POST.get("quantity")

    current = Decimal(str(entries.get(key, "0")))
    if action == "inc":
        current += Decimal("1")
    elif action == "dec":
        current -= Decimal("1")
    elif action == "remove":
        current = Decimal("0")
    elif qty_raw is not None:
        try:
            current = Decimal(str(qty_raw))
        except (InvalidOperation, ValueError):
            current = Decimal("1")

    if current <= 0:
        entries.pop(key, None)
    else:
        entries[key] = str(current)
    _save_cart_entries(request, shop, entries)

    cart_ctx = _get_cart_state(request, shop)
    return render_page(
        request,
        "sales/partials/pos_cart.html",
        cart_ctx,
        partial_template="sales/partials/pos_cart.html",
    )


@login_required
@require_http_methods(["POST"])
def pos_cart_clear(request):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    if shop:
        _save_cart_entries(request, shop, {})
    cart_ctx = _get_cart_state(request, shop)
    return render_page(
        request,
        "sales/partials/pos_cart.html",
        cart_ctx,
        partial_template="sales/partials/pos_cart.html",
    )


@login_required
@require_http_methods(["POST"])
def pos_checkout(request):
    tenant = get_active_tenant_context(request)
    shop = tenant["current_shop"]
    if not shop:
        messages.error(request, "Select a shop before completing a sale.")
        return htmx_redirect(request, reverse("sales:point_of_sale"))

    cart_ctx = _get_cart_state(request, shop)
    if not cart_ctx["cart_items"]:
        response = render_page(
            request,
            "sales/partials/pos_cart.html",
            cart_ctx,
            partial_template="sales/partials/pos_cart.html",
        )
        return attach_toast(response, "Cart is empty.", "warning")

    prefix = ((shop.extra_fields or {}).get("documents") or {}).get("receipt_prefix") or "RCP-"
    stamp = timezone.now().strftime("%Y%m%d%H%M%S")
    receipt_number = f"{prefix}{stamp}"

    with transaction.atomic():
        sale = Sale.objects.create(
            shop=shop,
            receipt_number=receipt_number,
            subtotal=cart_ctx["subtotal"],
            tax_amount=cart_ctx["tax_amount"],
            total=cart_ctx["total"],
        )
        for item in cart_ctx["cart_items"]:
            sp = item["shop_product"]
            SaleItem.objects.create(
                sale=sale,
                product=sp.product,
                product_name=sp.product.name,
                sku=sp.product.sku,
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                tax_amount=Decimal("0.00"),
                line_total=item["line_total"],
            )
            StockMovement.objects.create(
                shop_product=sp,
                movement_type=StockMovement.MovementType.SALE,
                quantity=-item["quantity"],
                reference=receipt_number,
                created_by=request.user,
            )

    _save_cart_entries(request, shop, {})
    messages.success(request, f"Sale {receipt_number} completed.")
    return htmx_redirect(request, reverse("sales:detail", kwargs={"pk": sale.id}))


@login_required
@require_http_methods(["GET"])
def sales(request):
    tenant = get_active_tenant_context(request)
    qs = (
        Sale.objects.filter(shop__in=tenant["shops"], deleted_at__isnull=True)
        .select_related("shop")
        .order_by("-created_at")
    )
    if tenant["current_shop"]:
        qs = qs.filter(shop=tenant["current_shop"])

    sale_filter = SaleFilter(request.GET, queryset=qs)
    table = SaleTable(sale_filter.qs)
    RequestConfig(request, paginate={"per_page": 20}).configure(table)

    agg = qs.aggregate(
        revenue=Coalesce(
            Sum("total"),
            Value(0, output_field=DecimalField(max_digits=12, decimal_places=2)),
        )
    )
    partial = (
        "partials/table_container.html"
        if getattr(request, "htmx", None) and request.htmx.target == "table-container"
        else None
    )
    return render_page(
        request,
        "sales/index.html",
        {
            "table": table,
            "filter": sale_filter,
            "sales_count": qs.count(),
            "total_revenue": agg["revenue"],
        },
        partial_template=partial,
    )


@login_required
@require_http_methods(["GET"])
def sale_detail(request, pk):
    tenant = get_active_tenant_context(request)
    sale = get_object_or_404(
        Sale.objects.select_related("shop").prefetch_related("items"),
        pk=pk,
        shop__in=tenant["shops"],
        deleted_at__isnull=True,
    )
    return render_page(request, "sales/detail.html", {"sale": sale})


@login_required
@require_http_methods(["GET"])
def invoices(request):
    return render_page(request, "sales/invoices.html")


@login_required
@require_http_methods(["GET"])
def quotations(request):
    return render_page(request, "sales/quotations.html")


@login_required
@require_http_methods(["GET"])
def returns_and_refunds(request):
    return render_page(request, "sales/returns_refunds.html")
