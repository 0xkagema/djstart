from django.contrib.auth.decorators import login_required
from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone

from config.mixins import get_active_tenant_context, render_page
from inventory.models import ShopProduct, StockMovement
from products.models import Product
from sales.models import Sale, SaleItem


@login_required
def home(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    shop = tenant["current_shop"]
    accessible_shops = tenant["shops"]
    today = timezone.localdate()

    # Honest defaults when no org/shop exists yet (never fabricate business metrics)
    sales_today_total = None
    transactions_today = 0
    total_products = 0
    low_stock_count = 0
    recent_sales = Sale.objects.none()
    top_products = []
    recent_movements = StockMovement.objects.none()

    if org:
        total_products = Product.objects.filter(
            organization=org,
            deleted_at__isnull=True,
        ).count()

        sales_qs = Sale.objects.filter(
            shop__in=accessible_shops,
            deleted_at__isnull=True,
        )
        if shop:
            sales_qs = sales_qs.filter(shop=shop)

        today_qs = sales_qs.filter(created_at__date=today)
        agg = today_qs.aggregate(
            total=Coalesce(
                Sum("total"),
                Value(0, output_field=DecimalField(max_digits=12, decimal_places=2)),
            ),
            count=Count("id"),
        )
        sales_today_total = agg["total"]
        transactions_today = agg["count"]
        recent_sales = sales_qs.select_related("shop").order_by("-created_at")[:5]

        # Top-selling products from real SaleItem records
        items_qs = SaleItem.objects.filter(sale__in=sales_qs)
        top_products = list(
            items_qs.values("product_name", "sku")
            .annotate(
                total_qty=Sum("quantity"),
                total_revenue=Sum("line_total"),
            )
            .order_by("-total_revenue")[:5]
        )

        # Low-stock calculation from ShopProduct stock movement sums (threshold: <= 5)
        sp_qs = ShopProduct.objects.filter(
            shop__in=accessible_shops,
            deleted_at__isnull=True,
        )
        if shop:
            sp_qs = sp_qs.filter(shop=shop)
        low_stock_count = (
            sp_qs.annotate(
                stock_qty=Coalesce(
                    Sum("stockmovement__quantity"),
                    Value(0, output_field=DecimalField(max_digits=12, decimal_places=3)),
                )
            )
            .filter(stock_qty__lte=5)
            .count()
        )

        mv_qs = StockMovement.objects.filter(
            shop_product__shop__in=accessible_shops,
            deleted_at__isnull=True,
        ).select_related("shop_product__product", "shop_product__shop", "created_by")
        if shop:
            mv_qs = mv_qs.filter(shop_product__shop=shop)
        recent_movements = mv_qs.order_by("-created_at")[:6]

    context = {
        "sales_today_total": sales_today_total,
        "transactions_today": transactions_today,
        "total_products": total_products,
        "low_stock_count": low_stock_count,
        "total_expenses": None,  # Expenses model not yet implemented
        "recent_sales": recent_sales,
        "top_products": top_products,
        "recent_movements": recent_movements,
        "has_org": org is not None,
        "has_shop": shop is not None,
        "today": today,
    }
    return render_page(request, "home/index.html", context)
