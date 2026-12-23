from django import forms

from products.models import Product

from .models import ShopProduct, StockMovement


class ShopProductForm(forms.ModelForm):
    class Meta:
        model = ShopProduct
        fields = ["product", "selling_price", "cost_price", "is_available"]
        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "selling_price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "cost_price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01", "min": "0"}),
            "is_available": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, organization=None, **kwargs):
        super().__init__(*args, **kwargs)
        # if shop is supplied, if there is a shopproduct for that shop, then the product field should only show products that are not already assigned to that shop
        
        if organization is not None:
            self.fields["product"].queryset = Product.objects.filter(
                organization=organization,
                deleted_at__isnull=True,
                is_active=True,
            ).order_by("name")
        else:
            self.fields["product"].queryset = Product.objects.none()


class StockAdjustmentForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = ["shop_product", "movement_type", "quantity", "reference"]
        widgets = {
            "shop_product": forms.Select(attrs={"class": "form-select"}),
            "movement_type": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "step": "0.001"}),
            "reference": forms.TextInput(attrs={"class": "form-control", "placeholder": "Reference / note"}),
        }

    def __init__(self, *args, shop=None, **kwargs):
        super().__init__(*args, **kwargs)
        if shop is not None:
            self.fields["shop_product"].queryset = (
                ShopProduct.objects.filter(shop=shop, deleted_at__isnull=True)
                .select_related("product")
                .order_by("product__name")
            )
            self.fields["shop_product"].label_from_instance = (
                lambda obj: f"{obj.product.name} ({obj.product.sku})"
            )
        else:
            self.fields["shop_product"].queryset = ShopProduct.objects.none()
