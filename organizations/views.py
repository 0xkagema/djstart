from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods

from config.mixins import (
    attach_toast,
    get_active_tenant_context,
    htmx_redirect,
    render_page,
)

from .forms import InvitationForm, OrganizationForm, RoleForm, TaxSettingsForm
from .models import Invitation, Membership, Role
from .services import create_invitation, create_organization_with_owner, revoke_invitation


@login_required
@require_http_methods(["GET", "POST"])
def create_organization(request):
    form = OrganizationForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        org, _ = create_organization_with_owner(
            owner=request.user,
            name=data["name"],
            address=data.get("address", ""),
            phone_number=data.get("phone_number", ""),
            email=data.get("email", ""),
            website=data.get("website", ""),
            logo=data.get("logo"),
        )
        request.session["current_organization_id"] = str(org.id)
        request.session.pop("current_shop_id", None)
        messages.success(request, f'Organization "{org.name}" created. Now add your first shop!')
        return htmx_redirect(request, reverse("shops:create_shop"))

    return render_page(request, "organizations/create.html", {"form": form})


@login_required
@require_http_methods(["POST"])
def switch_organization(request):
    tenant = get_active_tenant_context(request)
    org_id = request.POST.get("organization", "").strip()
    next_url = request.POST.get("next") or reverse("home:index")
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = reverse("home:index")

    allowed = {str(o.id): o for o in tenant["user_organizations"]}
    if org_id in allowed:
        request.session["current_organization_id"] = org_id
        request.session.pop("current_shop_id", None)
        messages.success(request, f"Switched organization to {allowed[org_id].name}.")
    else:
        messages.error(request, "You do not have access to the selected organization.")

    return htmx_redirect(request, next_url)


@login_required
@require_http_methods(["GET", "POST"])
def settings_view(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    if not org:
        return render_page(request, "organizations/settings.html", {"organization": None, "form": None})

    form = OrganizationForm(request.POST or None, request.FILES or None, instance=org)
    if request.method == "POST" and form.is_valid():
        form.save()
        if request.htmx:
            response = render_page(
                request,
                "organizations/settings.html",
                {"organization": org, "form": form},
            )
            return attach_toast(response, "Organization profile updated.", "success")
        messages.success(request, "Organization profile updated.")
        return htmx_redirect(request, reverse("organizations:settings"))

    return render_page(
        request,
        "organizations/settings.html",
        {"organization": org, "form": form},
    )


@login_required
@require_http_methods(["GET"])
def members_view(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    members = (
        Membership.objects.filter(organization=org, deleted_at__isnull=True)
        .select_related("user", "role")
        .order_by("user__email")
        if org
        else Membership.objects.none()
    )
    return render_page(
        request,
        "organizations/members.html",
        {"organization": org, "members": members},
    )


@login_required
@require_http_methods(["GET", "POST"])
def invitations_view(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    membership = tenant["current_membership"]

    form = InvitationForm(request.POST or None, organization=org)
    if request.method == "POST" and org and membership and form.is_valid():
        try:
            inv, _raw_token = create_invitation(
                organization=org,
                email=form.cleaned_data["email"],
                role=form.cleaned_data["role"],
                invited_by=membership,
            )
            messages.success(
                request,
                f"Invitation created for {inv.email}. Email delivery is not yet configured.",
            )
            return htmx_redirect(request, reverse("organizations:invitations"))
        except ValueError as exc:
            form.add_error(None, str(exc))

    invitations = (
        Invitation.objects.filter(organization=org, deleted_at__isnull=True)
        .select_related("role", "invited_by__user")
        .order_by("-created_at")
        if org
        else Invitation.objects.none()
    )
    return render_page(
        request,
        "organizations/invitations.html",
        {"organization": org, "invitations": invitations, "form": form},
    )


@login_required
@require_http_methods(["POST"])
def revoke_invitation_view(request, invitation_id):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    if not org:
        return htmx_redirect(request, reverse("organizations:invitations"))

    invitation = get_object_or_404(Invitation, pk=invitation_id, organization=org)
    try:
        revoke_invitation(invitation=invitation, organization=org)
        messages.success(request, f"Revoked invitation for {invitation.email}.")
    except ValueError as exc:
        messages.error(request, str(exc))
    return htmx_redirect(request, reverse("organizations:invitations"))


@login_required
@require_http_methods(["GET", "POST"])
def roles_view(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    form = RoleForm(request.POST or None)
    if request.method == "POST" and org and form.is_valid():
        role = form.save(commit=False)
        role.organization = org
        role.save()
        form.save_m2m()
        messages.success(request, f'Role "{role.name}" created.')
        return htmx_redirect(request, reverse("organizations:roles"))

    roles = (
        Role.objects.filter(organization=org)
        .prefetch_related("permissions")
        .order_by("-is_owner", "name")
        if org
        else Role.objects.none()
    )
    return render_page(
        request,
        "organizations/roles.html",
        {"organization": org, "roles": roles, "form": form},
    )


@login_required
@require_http_methods(["GET", "POST"])
def tax_settings_view(request):
    tenant = get_active_tenant_context(request)
    org = tenant["current_organization"]
    if not org:
        return render_page(request, "organizations/tax_settings.html", {"organization": None, "form": None})

    initial = (org.extra_fields or {}).get("tax", {})
    form = TaxSettingsForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        cleaned = dict(form.cleaned_data)
        if cleaned.get("default_tax_rate") is not None:
            cleaned["default_tax_rate"] = str(cleaned["default_tax_rate"])
        extra = dict(org.extra_fields or {})
        extra["tax"] = cleaned
        org.extra_fields = extra
        org.save(update_fields=["extra_fields", "updated_at"])
        if request.htmx:
            response = render_page(
                request,
                "organizations/tax_settings.html",
                {"organization": org, "form": form},
            )
            return attach_toast(response, "Tax configuration saved.", "success")
        messages.success(request, "Tax configuration saved.")
        return htmx_redirect(request, reverse("organizations:tax_settings"))

    return render_page(
        request,
        "organizations/tax_settings.html",
        {"organization": org, "form": form},
    )
