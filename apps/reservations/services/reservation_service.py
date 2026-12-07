from django.db import transaction
from django.utils import timezone

from rest_framework.exceptions import (
    NotFound,
    PermissionDenied,
    ValidationError,
)

from apps.reservations.constants import (
    MAX_PENDING_RESERVATIONS,
    PENDING_TTL,
)
from apps.reservations.models import Reservation
from apps.reservations.repositories import ReservationRepository
from apps.users.repositories import UserRepository


class ReservationService:

    @staticmethod
    def get_reservations(user, status=None):
        is_renter = UserRepository.is_in_group(user, "Renter")
        is_landlord = UserRepository.is_in_group(user, "Landlord")

        if not is_renter and not is_landlord:
            raise PermissionDenied("Access denied.")

        if status is not None and status not in Reservation.Status.values:
            raise ValidationError({
                "status": "Invalid reservation status."
            })

        return ReservationRepository.get_for_user(
            user,
            is_renter,
            is_landlord,
            status,
        )

    @staticmethod
    @transaction.atomic
    def create_reservation(renter, validated_data):
        ReservationRepository.lock_renter(renter.id)

        listing = ReservationRepository.get_listing_for_update(
            validated_data["listing"].pk
        )

        if listing is None:
            raise NotFound("Listing not found.")

        if not listing.is_active:
            raise ValidationError("Listing is not active.")

        if listing.owner_id == renter.id:
            raise ValidationError("You cannot book your own listing.")

        now = timezone.now()
        today = timezone.localdate(now)

        start_date = validated_data["start_date"]
        end_date = validated_data["end_date"]

        if start_date <= today:
            raise ValidationError("Start date must be in the future.")

        pending_count = ReservationRepository.count_active_pending(
            renter, now, today
        )

        if pending_count >= MAX_PENDING_RESERVATIONS:
            raise ValidationError(
                f"Maximum {MAX_PENDING_RESERVATIONS} pending "
                f"reservations are allowed."
            )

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

        now = timezone.now()
        today = timezone.localdate(now)

        is_renter = reservation.renter_id == user.id
        is_owner = listing.owner_id == user.id

        if action == "cancel":
            if not is_renter and not is_owner:
                raise PermissionDenied("Access denied.")

        elif action in ["confirm", "reject"]:
            if not is_owner:
                raise PermissionDenied("This is not your listing.")

        else:
            raise ValidationError("Invalid action.")

        if reservation.status == Reservation.Status.PENDING:
            if (
                reservation.created_at <= now - PENDING_TTL
                or reservation.start_date <= today
            ):
                raise ValidationError("Reservation has expired.")

        if action == "cancel":

            allowed_statuses = (
                [
                    Reservation.Status.PENDING,
                    Reservation.Status.CONFIRMED,
                ]
                if is_renter
                else [Reservation.Status.CONFIRMED]
            )

            if reservation.status not in allowed_statuses:
                raise ValidationError(
                    "Reservation cannot be cancelled."
                )

            if reservation.start_date <= today:
                raise ValidationError(
                    "Cancellation is only allowed before the start date."
                )

            new_status = Reservation.Status.CANCELLED

        elif action == "confirm":

            if reservation.status != Reservation.Status.PENDING:
                raise ValidationError("Reservation is not pending.")

            if not listing.is_active:
                raise ValidationError("Listing is not active.")

            if ReservationRepository.has_overlap(
                listing,
                reservation.start_date,
                reservation.end_date,
                exclude_id=reservation.id,
            ):
                raise ValidationError("Booking dates overlap.")

            new_status = Reservation.Status.CONFIRMED

        else:

            if reservation.status != Reservation.Status.PENDING:
                raise ValidationError("Reservation is not pending.")

            new_status = Reservation.Status.REJECTED

        return ReservationRepository.update_status(
            reservation, new_status
        )

    @staticmethod
    def sync_statuses():
        now = timezone.now()
        today = timezone.localdate(now)

        expired = ReservationRepository.expire_pending(now, today)
        completed = ReservationRepository.complete_reservations(
            now, today
        )

        return {
            "expired": expired,
            "completed": completed,
        }