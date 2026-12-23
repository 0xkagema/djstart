"""Shared model mixins, HTMX rendering helpers, and tenant-scoping utilities."""

from __future__ import annotations

import json
from typing import Any

from django.contrib.auth import get_user_model
from django.db import models
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django_htmx.http import HttpResponseClientRedirect


class TimestampedModel(models.Model):
    """
    Abstract base class that provides created_at, updated_at, and deleted_at fields.
    """

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        abstract = True


class UserAuditModel(models.Model):
    """Track when a record was created and last modified and by whom."""

    created_by = models.ForeignKey(
        get_user_model(),
        on_delete=models.SET_NULL,
        related_name="%(class)s_created_by",
        verbose_name="Created By",
        null=True,
    )
    updated_by = models.ForeignKey(
        get_user_model(),
        on_delete=models.SET_NULL,
        related_name="%(class)s_updated_by",
        verbose_name="Last Modified By",
        null=True,
    )

    class Meta:
        abstract = True


# ---------------------------------------------------------------------------
# HTMX helpers
# ---------------------------------------------------------------------------


def is_htmx_request(request: HttpRequest) -> bool:
    """Return True if the request was sent by HTMX."""
    return bool(getattr(request, "htmx", False))


def is_htmx_fragment_request(request: HttpRequest) -> bool:
    """Return True when the view should return the `#main-content` fragment only.

    Full-page HTML is returned for:
    - normal HTTP requests (direct URL access, browser refresh)
    - HTMX history restore requests (back/forward cache misses)
    - requests explicitly targeting `body`
    """
    htmx = getattr(request, "htmx", None)
    if not htmx:
        return False
    if getattr(htmx, "history_restore_request", False):
        return False
    if getattr(htmx, "target", None) == "body":
        return False
    return True


def _add_vary_htmx(response: HttpResponse) -> HttpResponse:
    """Ensure caches never conflate full-page and HTMX fragment responses."""
    vary = response.get("Vary", "")
    parts = [p.strip() for p in vary.split(",") if p.strip()]
    for header in ("HX-Request", "HX-Target"):
        if header.lower() not in {p.lower() for p in parts}:
            parts.append(header)
    response["Vary"] = ", ".join(parts)
    return response


def attach_htmx_trigger(response: HttpResponse, events: dict[str, Any]) -> HttpResponse:
    """Merge JSON events into the HX-Trigger response header."""
    existing = response.get("HX-Trigger")
    payload: dict[str, Any] = {}
    if existing:
        try:
            parsed = json.loads(existing)
            if isinstance(parsed, dict):
                payload.update(parsed)
        except (TypeError, ValueError):
            payload[existing] = True
    payload.update(events)
    response["HX-Trigger"] = json.dumps(payload)
    return response


def attach_toast(response: HttpResponse, message: str, level: str = "success") -> HttpResponse:
    """Instruct the frontend toast manager to display a Bootstrap toast."""
    return attach_htmx_trigger(
        response,
        {"showToast": {"message": str(message), "level": level}},
    )


def render_page(
    request: HttpRequest,
    template_name: str,
    context: dict[str, Any] | None = None,
    *,
    status: int = 200,
    partial_template: str | None = None,
) -> HttpResponse:
    """Render a full page or an HTMX content fragment from the same view/template.

    Page templates extend ``base_template|default:"base.html"``. For HTMX
    navigation requests targeting ``#main-content``, ``base_template`` switches
    to ``partials/htmx_content.html`` so the navbar, sidebar, and footer stay
    mounted.
    """
    ctx = dict(context or {})
    if is_htmx_fragment_request(request):
        if partial_template:
            response = render(request, partial_template, ctx, status=status)
            return _add_vary_htmx(response)
        ctx["base_template"] = "partials/htmx_content.html"
    else:
        ctx.setdefault("base_template", "base.html")

    response = render(request, template_name, ctx, status=status)
    return _add_vary_htmx(response)


def htmx_redirect(request: HttpRequest, to: str) -> HttpResponse:
    """Redirect via HX-Redirect for HTMX requests or HTTP 302 otherwise."""
    if is_htmx_request(request):
        return _add_vary_htmx(HttpResponseClientRedirect(to))
    return redirect(to)


class HTMXRequestMixin:
    """Reusable helpers for handling HTMX and non-HTMX requests in class-based views."""

    template_name: str | None = None
    htmx_template_name: str | None = None

    def is_htmx_request(self, request: HttpRequest) -> bool:
        return is_htmx_request(request)

    def use_htmx_template(self, request: HttpRequest) -> bool:
        return is_htmx_fragment_request(request) and bool(self.htmx_template_name)

    def get_template_name(self, request: HttpRequest) -> str:
        if self.use_htmx_template(request):
            return str(self.htmx_template_name)
        if not self.template_name:
            raise ValueError(
                "template_name must be set on the view or passed explicitly"
            )
        return self.template_name

    def render_for_request(
        self,
        request: HttpRequest,
        context: dict | None = None,
        *,
        template_name: str | None = None,
        htmx_template_name: str | None = None,
        status: int = 200,
    ) -> HttpResponse:
        if htmx_template_name is not None:
            self.htmx_template_name = htmx_template_name
        partial = self.htmx_template_name if self.use_htmx_template(request) else None
        selected = template_name or self.template_name
        if not selected:
            raise ValueError(
                "template_name must be set on the view or passed explicitly"
            )
        return render_page(
            request,
            selected,
            context,
            status=status,
            partial_template=partial,
        )

    def redirect_for_request(self, request: HttpRequest, to: str) -> HttpResponse:
        return htmx_redirect(request, to)

    def handle_by_request_type(
        self,
        request: HttpRequest,
        *,
        htmx_handler,
        non_htmx_handler,
    ) -> HttpResponse:
        if self.is_htmx_request(request):
            return htmx_handler()
        return non_htmx_handler()


# ---------------------------------------------------------------------------
# Tenant & Shop context helpers (single source of truth)
# ---------------------------------------------------------------------------


def get_active_tenant_context(request: HttpRequest) -> dict[str, Any]:
    """Resolve the authenticated user's active organization, membership, and shops.

    All IDs read from the session are strictly validated against the user's
    active memberships and shop access records. Results are cached on the
    request object so context processors and views do not repeat queries.
    """
    cached = getattr(request, "_dz_tenant_context", None)
    if cached is not None:
        return cached

    from organizations.models import Membership, MembershipShop
    from shops.models import Shop

    ctx: dict[str, Any] = {
        "current_organization": None,
        "user_organizations": [],
        "current_membership": None,
        "current_shop": None,
        "shops": Shop.objects.none(),
    }

    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        request._dz_tenant_context = ctx  # type: ignore[attr-defined]
        return ctx

    memberships = list(
        Membership.objects.filter(
            user=user,
            status=Membership.Status.ACTIVE,
            organization__is_active=True,
            organization__deleted_at__isnull=True,
        )
        .select_related("organization", "role")
        .order_by("organization__name", "joined_at")
    )

    if not memberships:
        request._dz_tenant_context = ctx  # type: ignore[attr-defined]
        return ctx

    organizations = [m.organization for m in memberships]
    ctx["user_organizations"] = organizations

    session_org_id = request.session.get("current_organization_id")
    active_membership = None
    if session_org_id:
        for m in memberships:
            if str(m.organization_id) == str(session_org_id):
                active_membership = m
                break

    if active_membership is None:
        active_membership = memberships[0]
        if session_org_id and str(session_org_id) != str(active_membership.organization_id):
            request.session["current_organization_id"] = str(active_membership.organization_id)

    active_org = active_membership.organization
    ctx["current_membership"] = active_membership
    ctx["current_organization"] = active_org

    # Resolve accessible shops strictly within the active organization.
    base_shops = Shop.objects.filter(
        org=active_org,
        deleted_at__isnull=True,
    ).select_related("org").order_by("name")

    if (
        active_membership.has_all_shops_access
        or active_membership.role.is_owner
        or active_org.owner_id == user.id
    ):
        accessible_shops = base_shops
    else:
        allowed_shop_ids = MembershipShop.objects.filter(
            membership=active_membership,
            deleted_at__isnull=True,
        ).values_list("shop_id", flat=True)
        accessible_shops = base_shops.filter(id__in=allowed_shop_ids)

    ctx["shops"] = accessible_shops

    session_shop_id = request.session.get("current_shop_id")
    current_shop = None
    if session_shop_id:
        try:
            current_shop = accessible_shops.filter(id=session_shop_id).first()
        except (ValueError, TypeError):
            current_shop = None

    if current_shop is None:
        current_shop = accessible_shops.filter(is_active=True).first() or accessible_shops.first()
        if session_shop_id:
            if current_shop is not None:
                request.session["current_shop_id"] = str(current_shop.id)
            else:
                request.session.pop("current_shop_id", None)

    ctx["current_shop"] = current_shop
    request._dz_tenant_context = ctx  # type: ignore[attr-defined]
    return ctx


def get_scoped_shop_or_404(request: HttpRequest, shop_id):
    """Fetch a shop strictly within the authenticated user's accessible shops."""
    tenant = get_active_tenant_context(request)
    return get_object_or_404(tenant["shops"], id=shop_id)


def get_active_organization(request: HttpRequest):
    """Convenience helper returning the active organization or None."""
    return get_active_tenant_context(request)["current_organization"]


def get_active_shop(request: HttpRequest):
    """Convenience helper returning the active shop or None."""
    return get_active_tenant_context(request)["current_shop"]
