from allauth.account.models import EmailAddress
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from config.mixins import attach_toast, get_active_tenant_context, htmx_redirect, render_page

from .forms import ProfileForm


@login_required
@require_http_methods(["GET", "POST"])
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        if request.htmx:
            response = render_page(
                request,
                "accs/profile.html",
                {
                    "form": form,
                    "email_addresses": EmailAddress.objects.filter(user=request.user),
                    "tenant": get_active_tenant_context(request),
                },
            )
            return attach_toast(response, "Profile updated successfully.", "success")
        messages.success(request, "Profile updated successfully.")
        return htmx_redirect(request, reverse("accs:profile"))

    email_addresses = EmailAddress.objects.filter(user=request.user)
    return render_page(
        request,
        "accs/profile.html",
        {
            "form": form,
            "email_addresses": email_addresses,
            "tenant": get_active_tenant_context(request),
        },
    )
