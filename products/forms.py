from django import forms

from .models import Category, Product


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "parent"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Beverages"}),
            "parent": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, organization=None, **kwargs):
        super().__init__(*args, **kwargs)
        if organization is not None:
            qs = Category.objects.filter(organization=organization, deleted_at__isnull=True).order_by("name")
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            self.fields["parent"].queryset = qs
        else:
            self.fields["parent"].queryset = Category.objects.none()


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "category", "sku", "barcode", "description", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Product name"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "sku": forms.TextInput(attrs={"class": "form-control", "placeholder": "SKU-001"}),
            "barcode": forms.TextInput(attrs={"class": "form-control", "placeholder": "Optional barcode"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, organization=None, **kwargs):
        super().__init__(*args, **kwargs)
        if organization is not None:
            self.fields["category"].queryset = Category.objects.filter(
                organization=organization,
                deleted_at__isnull=True,
            ).order_by("name")
        else:
            self.fields["category"].queryset = Category.objects.none()
