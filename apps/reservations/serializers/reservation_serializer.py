from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from apps.reservations.constants import (
    MAX_ADVANCE_DAYS,
    MAX_STAY_DAYS,
)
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
        today = timezone.localdate()

        if start_date <= today:
            raise serializers.ValidationError({
                "start_date": "Start date must be in the future."
            })

        if end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "End date must be after start date."
            })

        if start_date > today + timedelta(days=MAX_ADVANCE_DAYS):
            raise serializers.ValidationError({
                "start_date": (
                    f"Cannot book more than "
                    f"{MAX_ADVANCE_DAYS} days in advance."
                )
            })

        if (end_date - start_date).days > MAX_STAY_DAYS:
            raise serializers.ValidationError({
                "end_date": (
                    f"Maximum stay is {MAX_STAY_DAYS} days."
                )
            })

        return attrs