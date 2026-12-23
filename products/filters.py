import django_filters
from django import forms
from django.db.models import Q

from .models import Category, Product


class ProductFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(
        method="filter_search",
        label="Search",
        widget=forms.TextInput(
            attrs={"class": "form-control form-control-sm", "placeholder": "Name, SKU, barcode..."}
        ),
    )
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.none(),
        empty_label="All categories",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )
    is_active = django_filters.ChoiceFilter(
        label="Status",
        choices=(("true", "Active"), ("false", "Inactive")),
        method="filter_active",
        empty_label="All statuses",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )

    class Meta:
        model = Product
        fields = ["q", "category", "is_active"]

    def __init__(self, *args, organization=None, **kwargs):
        super().__init__(*args, **kwargs)
        if organization is not None:
            self.filters["category"].queryset = Category.objects.filter(
                organization=organization,
                deleted_at__isnull=True,
            ).order_by("name")

    def filter_search(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value) | Q(sku__icontains=value) | Q(barcode__icontains=value)
        )

    def filter_active(self, queryset, name, value):
        if value == "true":
            return queryset.filter(is_active=True)
        if value == "false":
            return queryset.filter(is_active=False)
        return queryset
