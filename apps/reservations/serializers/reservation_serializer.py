from django.utils import timezone
from rest_framework import serializers

from apps.reservations.models import Reservation


class ReservationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Reservation

        fields = (
            "id",
            "renter",
            "listing",
            "start_date",
            "end_date",
            "status",
            "price_at_booking",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "renter",
            "status",
            "price_at_booking",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        start_date = attrs["start_date"]
        end_date = attrs["end_date"]

        if start_date < timezone.localdate():
            raise serializers.ValidationError(
                {"start_date": "Start date cannot be in the past."}
            )

        if end_date <= start_date:
            raise serializers.ValidationError(
                {"end_date": "End date must be after start date."}
            )

        return attrs
