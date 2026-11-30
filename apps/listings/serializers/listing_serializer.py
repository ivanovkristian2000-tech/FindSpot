from rest_framework import serializers

from apps.listings.models import Listing


class ListingSerializer(serializers.ModelSerializer):

    class Meta:
        model = Listing

        fields = (
            "id",
            "owner",
            "title",
            "description",
            "city",
            "district",
            "address",
            "postal_code",
            "unit",
            "price",
            "rooms",
            "property_type",
            "floor",
            "has_balcony",
            "is_active",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "owner",
            "created_at",
            "updated_at",
        )