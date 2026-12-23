from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods
from django_tables2 import RequestConfig

from config.mixins import (
    attach_toast,
    get_active_tenant_context,
    get_scoped_shop_or_404,
    htmx_redirect,
    render_page,
)
from inventory.models import ShopProduct
from sales.models import Sale

from .filters import ShopFilter
from .forms import ShopDocumentSettingsForm, ShopForm
from .models import Shop
from .tables import ShopTable


@login_required
@require_http_methods(["GET"])
def shops_list(request):
    tenant = get_active_tenant_context(request)
    qs = tenant["shops"]
    shop_filter = ShopFilter(request.GET, queryset=qs)
    table = ShopTable(shop_filter.qs)
    RequestConfig(request, paginate={"per_page": 15}).configure(table)

    partial = (
        "partials/table_container.html"
        if getattr(request, "htmx", None) and request.htmx.target == "table-container"
        else None
    )
    return render_page(
        request,
        "shops/index.html",
        {
            "table": table,
            "filter": shop_filter,
            "shops_count": qs.count(),
            "active_count": qs.filter(is_active=True).count(),
            "has_org": tenant["current_organization"] is not None,
        },
        partial_template=partial,
    )


@login_required
@require_http_methods(["GET", "POST"])
def create_shop(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    if not org:
        messages.warning(request, "Create an organization before adding a shop.")
        return htmx_redirect(request, reverse("organizations:create"))

    form = ShopForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        shop = form.save(commit=False)
        shop.org = org
        shop.save()
        request.session["current_shop_id"] = str(shop.id)
        messages.success(request, f'Shop "{shop.name}" created successfully.')
        return htmx_redirect(request, reverse("shops:shop_detail", kwargs={"shop_id": shop.id}))

    return render_page(
        request,
        "shops/new.html",
        {"form": form, "is_edit": False},
    )


@login_required
@require_http_methods(["GET", "POST"])
def edit_shop(request, shop_id):
    shop = get_scoped_shop_or_404(request, shop_id)
    form = ShopForm(request.POST or None, request.FILES or None, instance=shop)
    if request.method == "POST" and form.is_valid():
        shop = form.save()
        messages.success(request, f'Shop "{shop.name}" updated successfully.')
        return htmx_redirect(request, reverse("shops:shop_detail", kwargs={"shop_id": shop.id}))

    return render_page(
        request,
        "shops/new.html",
        {"form": form, "shop": shop, "is_edit": True},
    )


@login_required
@require_http_methods(["GET"])
def shop_detail(request, shop_id):
    shop = get_scoped_shop_or_404(request, shop_id)
    product_count = ShopProduct.objects.filter(shop=shop, deleted_at__isnull=True).count()
    sales_count = Sale.objects.filter(shop=shop, deleted_at__isnull=True).count()
    return render_page(
        request,
        "shops/detail.html",
        {
            "shop": shop,
            "product_count": product_count,
            "sales_count": sales_count,
            "doc_settings": (shop.extra_fields or {}).get("documents", {}),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def document_settings(request, shop_id=None):
    tenant = get_active_tenant_context(request)
    if shop_id is not None:
        shop = get_scoped_shop_or_404(request, shop_id)
    else:
        shop = tenant["current_shop"]

    if not shop:
        return render_page(
            request,
            "shops/document_settings.html",
            {"shop": None, "form": None},
        )

    existing = (shop.extra_fields or {}).get("documents", {})
    form = ShopDocumentSettingsForm(request.POST or None, initial=existing)
    if request.method == "POST" and form.is_valid():
        extra = dict(shop.extra_fields or {})
        extra["documents"] = form.cleaned_data
        shop.extra_fields = extra
        shop.save(update_fields=["extra_fields", "updated_at"])
        if request.htmx:
            response = render_page(
                request,
                "shops/document_settings.html",
                {"shop": shop, "form": form},
            )
            return attach_toast(response, "Receipt & invoice settings saved.", "success")
        messages.success(request, "Receipt & invoice settings saved.")
        return htmx_redirect(
            request,
            reverse("shops:shop_document_settings", kwargs={"shop_id": shop.id}),
        )

    return render_page(
        request,
        "shops/document_settings.html",
        {"shop": shop, "form": form},
    )


@login_required
@require_http_methods(["POST"])
def switch_shop(request):
    """Switch active shop strictly within the user's accessible shops."""
    tenant = get_active_tenant_context(request)
    shop_id = request.POST.get("shop", "").strip()
    next_url = request.POST.get("next") or reverse("home:index")
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = reverse("home:index")

    shop = tenant["shops"].filter(id=shop_id).first() if shop_id else None
    if shop is not None:
        request.session["current_shop_id"] = str(shop.id)
        messages.success(request, f"Switched active shop to {shop.name}.")
    else:
        messages.error(request, "You do not have access to the selected shop.")

    return htmx_redirect(request, next_url)
