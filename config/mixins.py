from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django_htmx.http import HttpResponseClientRedirect
from django.db import models
from django.contrib.auth import get_user_model


class TimestampedModel(models.Model):
    """
    Abstract base class that provides created_at and updated_at fields to models.

    This class is intended to be inherited by other models to automatically
    include timestamp fields for tracking creation and modification times.

    Fields:
        created_at (DateTimeField): The date and time when the instance was created.
        updated_at (DateTimeField): The date and time when the instance was last updated.
        deleted_at (DateTimeField): The date and time when the instance was deleted.

    Meta:
        abstract (bool): Indicates that this model is an abstract base class.
    """

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        abstract = True


class UserAuditModel(models.Model):
    """To path when the record was created and last modified"""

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


class HTMXRequestMixin:
    """
    Reusable helpers for handling HTMX and non-HTMX requests in class based views

    """

    template_name: str | None = None
    htmx_template_name: str | None = None

    def is_htmx_request(self, request: HttpRequest) -> bool:
        return bool(getattr(request, "htmx", False))

    def use_htmx_template(self, request: HttpRequest) -> bool:
        return self.is_htmx_request(request) and bool(self.htmx_template_name)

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
        selected_template = template_name or self.get_template_name(request)
        return render(request, selected_template, context or {}, status=status)

    def redirect_for_request(self, request: HttpRequest, to: str) -> HttpResponse:
        if self.is_htmx_request(request):
            return HttpResponseClientRedirect(to)
        return redirect(to)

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
