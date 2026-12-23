from django import forms

from .models import Shop


class ShopForm(forms.ModelForm):
    class Meta:
        model = Shop
        fields = [
            "name",
            "address",
            "phone_number",
            "email",
            "website",
            "is_active",
            "logo",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Nairobi CBD Branch"}),
            "address": forms.TextInput(attrs={"class": "form-control", "placeholder": "Street, Building, City"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "+254 700 000 000"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "branch@example.com"}),
            "website": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://example.com"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "logo": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class ShopDocumentSettingsForm(forms.Form):
    """Stores receipt and invoice preferences in Shop.extra_fields JSON."""

    receipt_header = forms.CharField(
        required=False,
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Thank you for shopping with us!"}),
    )
    receipt_footer = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Goods once sold cannot be returned without a receipt."}),
    )
    tax_pin = forms.CharField(
        required=False,
        max_length=64,
        label="Tax / VAT PIN",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "P000000000X"}),
    )
    invoice_prefix = forms.CharField(
        required=False,
        max_length=20,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "INV-"}),
    )
    receipt_prefix = forms.CharField(
        required=False,
        max_length=20,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "RCP-"}),
    )
    currency_code = forms.CharField(
        required=False,
        max_length=10,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "KES"}),
    )
    show_logo = forms.BooleanField(
        required=False,
        label="Show shop logo on receipts and invoices",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )
