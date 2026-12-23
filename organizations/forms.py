from django import forms

from .models import Invitation, Organization, Role


class OrganizationForm(forms.ModelForm):
    class Meta:
        model = Organization
        fields = [
            "name",
            "address",
            "phone_number",
            "email",
            "website",
            "logo",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. kLabs Retail Ltd"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Business address"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "+254 700 000 000"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "hello@business.com"}),
            "website": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://business.com"}),
            "logo": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class RoleForm(forms.ModelForm):
    class Meta:
        model = Role
        fields = ["name", "description", "permissions"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Store Manager"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "permissions": forms.CheckboxSelectMultiple(),
        }


class InvitationForm(forms.ModelForm):
    class Meta:
        model = Invitation
        fields = ["email", "role"]
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "colleague@example.com"}),
            "role": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, organization=None, **kwargs):
        super().__init__(*args, **kwargs)
        if organization is not None:
            self.fields["role"].queryset = Role.objects.filter(organization=organization).order_by("name")
        else:
            self.fields["role"].queryset = Role.objects.none()


class TaxSettingsForm(forms.Form):
    """Stores organization-level tax preferences in Organization.extra_fields JSON."""

    tax_enabled = forms.BooleanField(
        required=False,
        label="Enable tax calculation on sales",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )
    tax_name = forms.CharField(
        required=False,
        max_length=50,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "VAT"}),
    )
    default_tax_rate = forms.DecimalField(
        required=False,
        max_digits=5,
        decimal_places=2,
        min_value=0,
        max_value=100,
        label="Default tax rate (%)",
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "placeholder": "16.00"}),
    )
    tax_inclusive = forms.BooleanField(
        required=False,
        label="Prices include tax by default",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )
    tax_pin = forms.CharField(
        required=False,
        max_length=64,
        label="Organization Tax / PIN Number",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "P000000000X"}),
    )
