from django_components import Component, register


@register("dz_stat_card")
class StatCard(Component):
    """Consistent KPI / summary card using Bootstrap 5 + Bootstrap Icons."""

    template = """
    <div class="card h-100 border-0 shadow-sm">
        <div class="card-body d-flex align-items-center gap-3">
            <div class="rounded-3 bg-{{ theme|default:'primary' }} bg-opacity-10 text-{{ theme|default:'primary' }} d-flex align-items-center justify-content-center flex-shrink-0"
                 style="width: 3rem; height: 3rem;">
                <i class="bi {{ icon|default:'bi-bar-chart' }} fs-4" aria-hidden="true"></i>
            </div>
            <div class="min-w-0 flex-grow-1">
                <div class="text-body-secondary small text-truncate">{{ label }}</div>
                <div class="fs-4 fw-bold lh-sm">{{ value }}</div>
                {% if subtitle %}
                <div class="text-body-secondary small mt-1">{{ subtitle }}</div>
                {% endif %}
            </div>
            {% if url %}
            <a href="{{ url }}"
               class="btn btn-sm btn-link text-body-secondary p-1"
               aria-label="View {{ label }}"
               hx-get="{{ url }}"
               hx-target="#main-content"
               hx-swap="innerHTML"
               hx-push-url="true"
               hx-indicator="#dz-htmx-indicator">
                <i class="bi bi-arrow-right"></i>
            </a>
            {% endif %}
        </div>
    </div>
    """

    def get_template_data(self, args, kwargs, slots, context):
        return {
            "label": kwargs.get("label", ""),
            "value": kwargs.get("value", "0"),
            "subtitle": kwargs.get("subtitle", ""),
            "icon": kwargs.get("icon", "bi-bar-chart"),
            "theme": kwargs.get("theme", "primary"),
            "url": kwargs.get("url", ""),
        }
