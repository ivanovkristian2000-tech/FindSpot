from django.db import transaction
from django.utils import timezone

from rest_framework.exceptions import (
    NotFound,
    PermissionDenied,
    ValidationError,
)

from apps.reservations.models import Reservation
from apps.reservations.repositories import ReservationRepository
from apps.users.repositories import UserRepository


class ReservationService:

    @staticmethod
    def get_reservations(user):
        is_renter = UserRepository.is_in_group(user, "Renter")
        is_landlord = UserRepository.is_in_group(user, "Landlord")

        if not is_renter and not is_landlord:
            raise PermissionDenied("Access denied.")

        return ReservationRepository.get_for_user(
            user,
            is_renter,
            is_landlord,
        )

    @staticmethod
    @transaction.atomic
    def create_reservation(renter, validated_data):
        listing = ReservationRepository.get_listing_for_update(
            validated_data["listing"].pk
        )

        if listing is None:
            raise NotFound("Listing not found.")

        if not listing.is_active:
            raise ValidationError("Listing is not active.")

        if listing.owner_id == renter.id:
            raise ValidationError("You cannot book your own listing.")

        start_date = validated_data["start_date"]
        end_date = validated_data["end_date"]

        if ReservationRepository.has_overlap(
            listing, start_date, end_date
        ):
            raise ValidationError(
                "Listing is already booked for these dates."
            )

        return ReservationRepository.create(
            renter=renter,
            listing=listing,
            start_date=start_date,
            end_date=end_date,
            price_at_booking=listing.price,
            status=Reservation.Status.PENDING,
        )

    @staticmethod
    @transaction.atomic
    def change_status(user, reservation_id, action):
        reservation = ReservationRepository.get_by_id(
            reservation_id
        )

        if reservation is None:
            raise NotFound("Reservation not found.")

        listing = ReservationRepository.get_listing_for_update(
            reservation.listing_id
        )

        reservation = ReservationRepository.get_for_update(
            reservation_id
        )

        if reservation is None or listing is None:
            raise NotFound("Reservation not found.")

        today = timezone.localdate()

        if action == "cancel":
            if reservation.renter_id != user.id:
                raise PermissionDenied("This is not your reservation.")

            if reservation.status not in [
                Reservation.Status.PENDING,
                Reservation.Status.CONFIRMED,
            ]:
                raise ValidationError("Reservation cannot be cancelled.")

            if reservation.start_date <= today:
                raise ValidationError(
                    "Cancellation is only allowed before the start date."
                )

            new_status = Reservation.Status.CANCELLED

        elif action in ["confirm", "reject"]:
            if listing.owner_id != user.id:
                raise PermissionDenied("This is not your listing.")

            if reservation.status != Reservation.Status.PENDING:
                raise ValidationError("Reservation is not pending.")

            if action == "confirm":
                if reservation.start_date < today:
                    raise ValidationError("Start date has already passed.")

                if ReservationRepository.has_overlap(
                    listing,
                    reservation.start_date,
                    reservation.end_date,
                    exclude_id=reservation.id,
                ):
                    raise ValidationError("Booking dates overlap.")

                new_status = Reservation.Status.CONFIRMED
            else:
                new_status = Reservation.Status.REJECTED

        else:
            raise ValidationError("Invalid action.")

        return ReservationRepository.update_status(
            reservation, new_status
        )
