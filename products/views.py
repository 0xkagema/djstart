from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django_tables2 import RequestConfig

from config.mixins import get_active_tenant_context, htmx_redirect, render_page
from inventory.models import ShopProduct

from .filters import ProductFilter
from .forms import CategoryForm, ProductForm
from .models import Category, Product
from .tables import ProductTable


@login_required
@require_http_methods(["GET"])
def product_list(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    qs = (
        Product.objects.filter(organization=org, deleted_at__isnull=True)
        .select_related("category")
        .order_by("name")
        if org
        else Product.objects.none()
    )
    product_filter = ProductFilter(request.GET, queryset=qs, organization=org)
    table = ProductTable(product_filter.qs)
    RequestConfig(request, paginate={"per_page": 20}).configure(table)

    partial = (
        "partials/table_container.html"
        if getattr(request, "htmx", None) and request.htmx.target == "table-container"
        else None
    )
    return render_page(
        request,
        "products/index.html",
        {
            "table": table,
            "filter": product_filter,
            "products_count": qs.count(),
            "active_count": qs.filter(is_active=True).count(),
            "categories_count": Category.objects.filter(organization=org, deleted_at__isnull=True).count()
            if org
            else 0,
        },
        partial_template=partial,
    )


@login_required
@require_http_methods(["GET", "POST"])
def product_create(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    if not org:
        messages.warning(request, "Create an organization before adding products.")
        return htmx_redirect(request, reverse("organizations:create"))

    form = ProductForm(request.POST or None, organization=org)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.organization = org
        product.save()
        messages.success(request, f'Product "{product.name}" created.')
        return htmx_redirect(request, reverse("products:detail", kwargs={"pk": product.id}))

    return render_page(request, "products/form.html", {"form": form, "is_edit": False})


@login_required
@require_http_methods(["GET", "POST"])
def product_edit(request, pk):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    product = get_object_or_404(Product, pk=pk, organization=org, deleted_at__isnull=True)
    form = ProductForm(request.POST or None, instance=product, organization=org)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        messages.success(request, f'Product "{product.name}" updated.')
        return htmx_redirect(request, reverse("products:detail", kwargs={"pk": product.id}))

    return render_page(
        request,
        "products/form.html",
        {"form": form, "product": product, "is_edit": True},
    )


@login_required
@require_http_methods(["GET"])
def product_detail(request, pk):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    product = get_object_or_404(
        Product.objects.select_related("category"),
        pk=pk,
        organization=org,
        deleted_at__isnull=True,
    )
    shop_listings = ShopProduct.objects.filter(
        product=product,
        shop__in=tenant["shops"],
        deleted_at__isnull=True,
    ).select_related("shop")
    return render_page(
        request,
        "products/detail.html",
        {"product": product, "shop_listings": shop_listings},
    )


@login_required
@require_http_methods(["GET", "POST"])
def categories_view(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    form = CategoryForm(request.POST or None, organization=org)
    if request.method == "POST" and org and form.is_valid():
        category = form.save(commit=False)
        category.organization = org
        category.save()
        messages.success(request, f'Category "{category.name}" created.')
        return htmx_redirect(request, reverse("products:categories"))

    categories = (
        Category.objects.filter(organization=org, deleted_at__isnull=True)
        .select_related("parent")
        .order_by("name")
        if org
        else Category.objects.none()
    )
    return render_page(
        request,
        "products/categories.html",
        {"categories": categories, "form": form},
    )


@login_required
@require_http_methods(["GET"])
def units_view(request):
    return render_page(request, "products/units.html")
