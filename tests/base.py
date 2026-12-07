from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.users.models import User
from apps.listings.models import Listing
from apps.reservations.models import Reservation


class BaseAPITestCase(APITestCase):

    @classmethod
    def setUpTestData(cls):
        renter_group, _ = Group.objects.get_or_create(name="Renter")
        landlord_group, _ = Group.objects.get_or_create(name="Landlord")

        cls.password = "TestOnly!2026"

        cls.renter = User.objects.create_user(
            email="renter@test.example",
            password=cls.password,
        )
        cls.renter.groups.add(renter_group)

        cls.renter2 = User.objects.create_user(
            email="renter2@test.example",
            password=cls.password,
        )
        cls.renter2.groups.add(renter_group)

        cls.landlord = User.objects.create_user(
            email="landlord@test.example",
            password=cls.password,
        )
        cls.landlord.groups.add(landlord_group)

        cls.landlord2 = User.objects.create_user(
            email="landlord2@test.example",
            password=cls.password,
        )
        cls.landlord2.groups.add(landlord_group)

        cls.listing = Listing.objects.create(
            owner=cls.landlord,
            title="Apartment in Hamburg",
            description="Beautiful apartment with balcony",
            city="Hamburg",
            district="Altona",
            address="Teststraße 15",
            postal_code="22765",
            unit="Apartment A",
            price=Decimal("950.00"),
            rooms=3,
            property_type="apartment",
            floor=2,
            has_balcony=True,
            is_active=True,
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def booking_data(self, start=10, duration=5):
        today = timezone.localdate()

        return {
            "listing": self.listing.pk,
            "start_date": (today + timedelta(days=start)).isoformat(),
            "end_date": (
                today + timedelta(days=start + duration)
            ).isoformat(),
        }

    def make_reservation(self, status, renter=None):
        today = timezone.localdate()

        return Reservation.objects.create(
            renter=renter or self.renter,
            listing=self.listing,
            start_date=today + timedelta(days=10),
            end_date=today + timedelta(days=15),
            status=status,
            price_at_booking=self.listing.price,
        )

    @staticmethod
    def items(response):
        if isinstance(response.data, dict):
            return response.data["results"]

        return response.data
