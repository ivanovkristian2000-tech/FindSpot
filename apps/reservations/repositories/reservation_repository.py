from django.contrib.auth import get_user_model
from django.db.models import Q

from apps.listings.models import Listing
from apps.reservations.constants import PENDING_TTL
from apps.reservations.models import Reservation


class ReservationRepository:

    @staticmethod
    def lock_renter(renter_id):
        return get_user_model().objects.select_for_update().get(
            pk=renter_id
        )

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
    def get_for_user(user, is_renter, is_landlord, status=None):
        conditions = Q(pk__in=[])

        if is_renter:
            conditions |= Q(renter=user)

        if is_landlord:
            conditions |= Q(listing__owner=user)

        queryset = Reservation.objects.filter(conditions)

        if status is not None:
            queryset = queryset.filter(status=status)

        return queryset

    @staticmethod
    def count_active_pending(renter, now, today):
        reservations = Reservation.objects.select_for_update().filter(
            renter=renter,
            status=Reservation.Status.PENDING,
            created_at__gt=now - PENDING_TTL,
            start_date__gt=today,
        )

        return len(list(
            reservations.values_list("pk", flat=True)
        ))

    @staticmethod
    def has_overlap(listing, start_date, end_date, exclude_id=None):
        reservations = Reservation.objects.select_for_update().filter(
            listing=listing,
            status=Reservation.Status.CONFIRMED,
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

    @staticmethod
    def expire_pending(now, today):
        return Reservation.objects.filter(
            Q(created_at__lte=now - PENDING_TTL)
            | Q(start_date__lte=today),
            status=Reservation.Status.PENDING,
        ).update(
            status=Reservation.Status.EXPIRED,
            updated_at=now,
        )

    @staticmethod
    def complete_reservations(now, today):
        return Reservation.objects.filter(
            status=Reservation.Status.CONFIRMED,
            end_date__lte=today,
        ).update(
            status=Reservation.Status.COMPLETED,
            updated_at=now,
        )