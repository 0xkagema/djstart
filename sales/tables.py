import django_tables2 as tables

from .models import Sale


class SaleTable(tables.Table):
    receipt_number = tables.TemplateColumn(
        template_code=(
            '<a href="{% url \'sales:detail\' record.id %}" class="fw-semibold text-decoration-none" '
            'hx-get="{% url \'sales:detail\' record.id %}" hx-target="#main-content" '
            'hx-swap="innerHTML" hx-push-url="true" hx-indicator="#dz-htmx-indicator">{{ record.receipt_number }}</a>'
        ),
        verbose_name="Receipt #",
    )
    shop = tables.Column(accessor="shop.name", verbose_name="Shop")
    created_at = tables.DateTimeColumn(format="Y-m-d H:i", verbose_name="Date")
    subtotal = tables.Column(verbose_name="Subtotal")
    tax_amount = tables.Column(verbose_name="Tax")
    total = tables.Column(verbose_name="Total")
    actions = tables.TemplateColumn(
        template_code=(
            '<a href="{% url \'sales:detail\' record.id %}" class="btn btn-sm btn-outline-secondary" '
            'hx-get="{% url \'sales:detail\' record.id %}" hx-target="#main-content" '
            'hx-swap="innerHTML" hx-push-url="true"><i class="bi bi-receipt me-1"></i>View</a>'
        ),
        orderable=False,
        verbose_name="",
        attrs={"td": {"class": "dz-row-actions text-end"}},
    )

    class Meta:
        model = Sale
        template_name = "django_tables2/adminlte.html"
        fields = ("receipt_number", "shop", "created_at", "subtotal", "tax_amount", "total", "actions")
        attrs = {"class": "table table-hover align-middle mb-0"}
        empty_text = "No sales recorded yet."
