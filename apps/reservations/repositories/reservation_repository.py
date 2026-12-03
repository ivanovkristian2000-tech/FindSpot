from django.db.models import Q

from apps.listings.models import Listing
from apps.reservations.models import Reservation


class ReservationRepository:

    @staticmethod
    def get_listing_for_update(listing_id):
        return Listing.objects.select_for_update().filter(
            pk=listing_id
        ).first()

    @staticmethod
    def get_by_id(reservation_id):
        return Reservation.objects.filter(
            pk=reservation_id
        ).first()

    @staticmethod
    def get_for_update(reservation_id):
        return Reservation.objects.select_for_update().filter(
            pk=reservation_id
        ).first()

    @staticmethod
    def get_for_user(user, is_renter, is_landlord):
        conditions = Q(pk__in=[])

        if is_renter:
            conditions |= Q(renter=user)

        if is_landlord:
            conditions |= Q(listing__owner=user)

        return Reservation.objects.filter(conditions)

    @staticmethod
    def has_overlap(listing, start_date, end_date, exclude_id=None):
        reservations = Reservation.objects.select_for_update().filter(
            listing=listing,
            status__in=[
                Reservation.Status.PENDING,
                Reservation.Status.CONFIRMED,
            ],
            start_date__lt=end_date,
            end_date__gt=start_date,
        )

        if exclude_id is not None:
            reservations = reservations.exclude(pk=exclude_id)

        return reservations.exists()

    @staticmethod
    def create(**data):
        return Reservation.objects.create(**data)

    @staticmethod
    def update_status(reservation, status):
        reservation.status = status
        reservation.save(
            update_fields=["status", "updated_at"]
        )

        return reservation
