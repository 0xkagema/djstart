import django_tables2 as tables

from .models import Shop


class ShopTable(tables.Table):
    name = tables.TemplateColumn(
        template_code=(
            '<a href="{% url \'shops:shop_detail\' record.id %}" class="fw-semibold text-decoration-none" '
            'hx-get="{% url \'shops:shop_detail\' record.id %}" hx-target="#main-content" '
            'hx-swap="innerHTML" hx-push-url="true" hx-indicator="#dz-htmx-indicator">{{ record.name }}</a>'
            '{% if current_shop and current_shop.id == record.id %}'
            ' <span class="badge text-bg-primary ms-1">Active</span>{% endif %}'
        ),
        verbose_name="Shop",
    )
    is_active = tables.TemplateColumn(
        template_code=(
            '{% if record.is_active %}{% component "dz_status_badge" status="active" / %}'
            '{% else %}{% component "dz_status_badge" status="inactive" / %}{% endif %}'
        ),
        verbose_name="Status",
    )
    actions = tables.TemplateColumn(
        template_code=(
            '<div class="btn-group btn-group-sm">'
            '<a href="{% url \'shops:shop_detail\' record.id %}" class="btn btn-outline-secondary" title="View" '
            'hx-get="{% url \'shops:shop_detail\' record.id %}" hx-target="#main-content" hx-swap="innerHTML" hx-push-url="true">'
            '<i class="bi bi-eye"></i></a>'
            '<a href="{% url \'shops:edit_shop\' record.id %}" class="btn btn-outline-primary" title="Edit" '
            'hx-get="{% url \'shops:edit_shop\' record.id %}" hx-target="#main-content" hx-swap="innerHTML" hx-push-url="true">'
            '<i class="bi bi-pencil"></i></a>'
            '</div>'
        ),
        orderable=False,
        verbose_name="Actions",
        attrs={"td": {"class": "dz-row-actions text-end"}, "th": {"class": "text-end"}},
    )

    class Meta:
        model = Shop
        template_name = "django_tables2/adminlte.html"
        fields = ("name", "address", "phone_number", "email", "is_active", "actions")
        attrs = {"class": "table table-hover align-middle mb-0"}
        empty_text = "No shops match your criteria."
