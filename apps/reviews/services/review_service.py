from django.db import transaction
from datetime import timedelta
from django.utils import timezone

from rest_framework.exceptions import (
    NotFound,
    PermissionDenied,
    ValidationError,
)

from apps.listings.services import ListingService
from apps.reservations.models import Reservation
from apps.reservations.repositories import ReservationRepository
from apps.reviews.repositories import ReviewRepository


class ReviewService:

    REVIEW_DEADLINE_DAYS = 30

    @staticmethod
    @transaction.atomic
    def create_review(user, validated_data):
        reservation = ReservationRepository.get_for_update(
            validated_data["reservation"].pk
        )

        if reservation is None:
            raise NotFound("Reservation not found.")

        if reservation.renter_id != user.id:
            raise PermissionDenied(
                "This is not your reservation."
            )

        if reservation.status != Reservation.Status.COMPLETED:
            raise ValidationError(
                "Only completed reservations can be reviewed."
            )

        if timezone.localdate() > (
                reservation.end_date
                + timedelta(days=ReviewService.REVIEW_DEADLINE_DAYS)
        ):
            raise ValidationError(
                "Reviews can only be submitted within 30 days after checkout."
            )

        if ReviewRepository.exists_for_reservation(reservation):
            raise ValidationError(
                "A review already exists for this reservation."
            )

        data = validated_data.copy()
        data["reservation"] = reservation

        return ReviewRepository.create(**data)

    @staticmethod
    def get_reviews(listing_id, user):
        listing = ListingService.get_public_listing(
            listing_id, user
        )

        return ReviewRepository.get_for_listing(listing.id)
