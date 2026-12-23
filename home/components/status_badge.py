from django_components import Component, register

STATUS_MAP = {
    "active": ("success", "Active"),
    "inactive": ("secondary", "Inactive"),
    "pending": ("warning", "Pending"),
    "accepted": ("success", "Accepted"),
    "expired": ("secondary", "Expired"),
    "revoked": ("danger", "Revoked"),
    "suspended": ("danger", "Suspended"),
    "available": ("success", "Available"),
    "unavailable": ("secondary", "Unavailable"),
    "low_stock": ("warning", "Low Stock"),
    "out_of_stock": ("danger", "Out of Stock"),
    "purchase": ("success", "Purchase"),
    "sale": ("primary", "Sale"),
    "adjustment": ("warning", "Adjustment"),
    "transfer_in": ("info", "Transfer In"),
    "transfer_out": ("info", "Transfer Out"),
    "return": ("secondary", "Return"),
    "damage": ("danger", "Damage"),
    "completed": ("success", "Completed"),
    "draft": ("secondary", "Draft"),
}


@register("dz_status_badge")
class StatusBadge(Component):
    """Consistent semantic Bootstrap 5 status badge."""

    template = '<span class="badge text-bg-{{ variant }}">{{ label }}</span>'

    def get_template_data(self, args, kwargs, slots, context):
        raw = str(kwargs.get("status", "")).strip()
        key = raw.lower()
        variant, default_label = STATUS_MAP.get(key, ("secondary", raw.replace("_", " ").title() or "Unknown"))
        return {
            "variant": kwargs.get("variant") or variant,
            "label": kwargs.get("label") or default_label,
        }
