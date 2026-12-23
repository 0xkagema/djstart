import django_filters
from django import forms
from django.db.models import Q

from .models import Shop


class ShopFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(
        method="filter_search",
        label="Search",
        widget=forms.TextInput(
            attrs={"class": "form-control form-control-sm", "placeholder": "Name, address, email, phone..."}
        ),
    )
    is_active = django_filters.ChoiceFilter(
        label="Status",
        choices=(("true", "Active"), ("false", "Inactive")),
        method="filter_active",
        empty_label="All statuses",
        widget=forms.Select(attrs={"class": "form-select form-select-sm"}),
    )

    class Meta:
        model = Shop
        fields = ["q", "is_active"]

    def filter_search(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value)
            | Q(address__icontains=value)
            | Q(email__icontains=value)
            | Q(phone_number__icontains=value)
        )

    def filter_active(self, queryset, name, value):
        if value == "true":
            return queryset.filter(is_active=True)
        if value == "false":
            return queryset.filter(is_active=False)
        return queryset
