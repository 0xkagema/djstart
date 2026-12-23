from django_components import Component, register


@register("dz_empty_state")
class EmptyState(Component):
    """Consistent empty state block with Bootstrap icon, message, and optional CTA."""

    template = """
    <div class="dz-empty-state">
        <div class="dz-empty-state-icon">
            <i class="bi {{ icon|default:'bi-inbox' }}" aria-hidden="true"></i>
        </div>
        <h5 class="fw-semibold mb-1">{{ title|default:"Nothing here yet" }}</h5>
        {% if message %}
        <p class="text-body-secondary mb-3 mx-auto" style="max-width: 32rem;">{{ message }}</p>
        {% endif %}
        {% if action_url and action_label %}
        <a href="{{ action_url }}"
           class="btn btn-{{ action_theme|default:'primary' }}"
           {% if action_modal %}
           hx-get="{{ action_url }}"
           hx-target="#dz-modal-dialog"
           hx-swap="innerHTML"
           {% elif action_htmx %}
           hx-get="{{ action_url }}"
           hx-target="#main-content"
           hx-swap="innerHTML"
           hx-push-url="true"
           hx-indicator="#dz-htmx-indicator"
           {% endif %}>
            {% if action_icon %}<i class="bi {{ action_icon }} me-1"></i>{% endif %}
            {{ action_label }}
        </a>
        {% endif %}
    </div>
    """

    def get_template_data(self, args, kwargs, slots, context):
        return {
            "icon": kwargs.get("icon", "bi-inbox"),
            "title": kwargs.get("title", "Nothing here yet"),
            "message": kwargs.get("message", ""),
            "action_url": kwargs.get("action_url", ""),
            "action_label": kwargs.get("action_label", ""),
            "action_icon": kwargs.get("action_icon", ""),
            "action_theme": kwargs.get("action_theme", "primary"),
            "action_htmx": kwargs.get("action_htmx", True),
            "action_modal": kwargs.get("action_modal", False),
        }
