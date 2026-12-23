import django_filters
from django import forms
from django.db.models import Q

from .models import Sale


class SaleFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(
        method="filter_search",
        label="Search",
        widget=forms.TextInput(
            attrs={"class": "form-control form-control-sm", "placeholder": "Receipt number..."}
        ),
    )

    class Meta:
        model = Sale
        fields = ["q"]

    def filter_search(self, queryset, name, value):
        return queryset.filter(Q(receipt_number__icontains=value))
