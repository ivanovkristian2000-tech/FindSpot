import django_filters

from django import forms
from django.db.models import Q

from apps.listings.models import Listing


class IntegerFilter(django_filters.Filter):
    field_class = forms.IntegerField


class ListingFilter(django_filters.FilterSet):

    search = django_filters.CharFilter(
        method="filter_search"
    )

    city = django_filters.CharFilter(
        field_name="city",
        lookup_expr="icontains"
    )

    district = django_filters.CharFilter(
        field_name="district",
        lookup_expr="icontains"
    )

    min_price = django_filters.NumberFilter(
        field_name="price",
        lookup_expr="gte",
        min_value=0
    )

    max_price = django_filters.NumberFilter(
        field_name="price",
        lookup_expr="lte",
        min_value=0
    )

    min_rooms = IntegerFilter(
        field_name="rooms",
        lookup_expr="gte",
        min_value=1
    )

    max_rooms = IntegerFilter(
        field_name="rooms",
        lookup_expr="lte",
        min_value=1
    )

    ordering = django_filters.OrderingFilter(
        fields=(
            ("price", "price"),
            ("created_at", "created_at"),
            ("views_count", "views_count"),
        )
    )

    def filter_search(self, queryset, name, value):
        return queryset.filter(
            Q(title__icontains=value)
            | Q(description__icontains=value)
        )

    class Meta:
        model = Listing
        fields = ["property_type"]
