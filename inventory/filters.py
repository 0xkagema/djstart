import django_filters
from django import forms
from django.db.models import Q

from .models import ShopProduct, StockMovement


class ShopProductFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(
        method="filter_search",
        label="Search",
        widget=forms.TextInput(
            attrs={"class": "form-control form-control-sm", "placeholder": "Product name or SKU..."}
        ),
    )
    is_available = django_filters.ChoiceFilter(
        label="Availability",
        choices=(("true", "Available"), ("false", "Unavailable")),
        method="filter_available",
        empty_label="All items",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )

    class Meta:
        model = ShopProduct
        fields = ["q", "is_available"]

    def filter_search(self, queryset, name, value):
        return queryset.filter(
            Q(product__name__icontains=value) | Q(product__sku__icontains=value)
        )

    def filter_available(self, queryset, name, value):
        if value == "true":
            return queryset.filter(is_available=True)
        if value == "false":
            return queryset.filter(is_available=False)
        return queryset


class StockMovementFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(
        method="filter_search",
        label="Search",
        widget=forms.TextInput(
            attrs={"class": "form-control form-control-sm", "placeholder": "Product or reference..."}
        ),
    )
    movement_type = django_filters.ChoiceFilter(
        label="Movement Type",
        choices=StockMovement.MovementType.choices,
        empty_label="All types",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )

    class Meta:
        model = StockMovement
        fields = ["q", "movement_type"]

    def filter_search(self, queryset, name, value):
        return queryset.filter(
            Q(shop_product__product__name__icontains=value)
            | Q(reference__icontains=value)
        )
