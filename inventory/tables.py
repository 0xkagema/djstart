import django_tables2 as tables

from .models import ShopProduct, StockMovement


class ShopProductTable(tables.Table):
    product = tables.Column(accessor="product.name", verbose_name="Product")
    sku = tables.Column(accessor="product.sku", verbose_name="SKU")
    stock_qty = tables.Column(verbose_name="Stock On Hand")
    selling_price = tables.Column(verbose_name="Selling Price")
    cost_price = tables.Column(default="—", verbose_name="Cost Price")
    is_available = tables.TemplateColumn(
        template_code=(
            '{% if record.is_available %}{% component "dz_status_badge" status="available" / %}'
            '{% else %}{% component "dz_status_badge" status="unavailable" / %}{% endif %}'
        ),
        verbose_name="Availability",
    )

    class Meta:
        model = ShopProduct
        template_name = "django_tables2/adminlte.html"
        fields = ("product", "sku", "stock_qty", "selling_price", "cost_price", "is_available")
        attrs = {"class": "table table-hover align-middle mb-0"}
        empty_text = "No shop inventory items found."


class StockMovementTable(tables.Table):
    product = tables.Column(accessor="shop_product.product.name", verbose_name="Product")
    movement_type = tables.TemplateColumn(
        template_code='{% component "dz_status_badge" status=record.movement_type label=record.get_movement_type_display / %}',
        verbose_name="Type",
    )
    created_by = tables.Column(accessor="created_by.email", verbose_name="Recorded By")
    created_at = tables.DateTimeColumn(format="Y-m-d H:i", verbose_name="Date")

    class Meta:
        model = StockMovement
        template_name = "django_tables2/adminlte.html"
        fields = ("created_at", "product", "movement_type", "quantity", "reference", "created_by")
        attrs = {"class": "table table-hover align-middle mb-0"}
        empty_text = "No stock movements recorded."
