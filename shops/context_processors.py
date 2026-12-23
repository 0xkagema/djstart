"""Context processor exposing active organization and shop context."""

from config.mixins import get_active_tenant_context


def current_shop_context(request):
    """Expose tenant-scoped organization, membership, shop list, and active shop."""
    tenant = get_active_tenant_context(request)
    return {
        "current_organization": tenant["current_organization"],
        "user_organizations": tenant["user_organizations"],
        "current_membership": tenant["current_membership"],
        "current_shop": tenant["current_shop"],
        "shops": tenant["shops"],
    }
