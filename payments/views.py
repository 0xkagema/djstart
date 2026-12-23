from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods

from config.mixins import get_active_tenant_context, render_page

from .models import PaymentGateway


@login_required
@require_http_methods(["GET"])
def transactions(request):
    return render_page(request, "payments/transactions.html")


@login_required
@require_http_methods(["GET"])
def methods(request):
    return render_page(request, "payments/methods.html")


@login_required
@require_http_methods(["GET"])
def gateways(request):
    """Display configured payment gateways WITHOUT ever exposing vault_secret_path."""
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    gateway_qs = (
        PaymentGateway.objects.filter(organization=org, deleted_at__isnull=True)
        .select_related("shop")
        .only("id", "organization", "shop", "provider", "display_name", "is_active", "created_at")
        .order_by("display_name")
        if org
        else PaymentGateway.objects.none()
    )
    return render_page(request, "payments/gateways.html", {"gateways": gateway_qs})


@login_required
@require_http_methods(["GET"])
def reconciliation(request):
    return render_page(request, "payments/reconciliation.html")
