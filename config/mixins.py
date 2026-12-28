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

