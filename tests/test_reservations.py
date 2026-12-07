from datetime import timedelta
from decimal import Decimal

from django.core.management import call_command
from django.utils import timezone

from apps.reservations.models import Reservation

from .base import BaseAPITestCase


class ReservationAPITests(BaseAPITestCase):

    def test_create_reservation(self):
        self.authenticate(self.renter)

        response = self.client.post(
            "/api/reservations/",
            self.booking_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "pending")
        self.assertEqual(response.data["renter"], self.renter.pk)
        self.assertEqual(
            Decimal(response.data["price_at_booking"]),
            Decimal("950.00"),
        )

    def test_landlord_cannot_book(self):
        self.authenticate(self.landlord)

        response = self.client.post(
            "/api/reservations/",
            self.booking_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_maximum_advance(self):
        self.authenticate(self.renter)

        response = self.client.post(
            "/api/reservations/",
            self.booking_data(start=366),
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("start_date", response.data)

    def test_maximum_stay(self):
        self.authenticate(self.renter)

        response = self.client.post(
            "/api/reservations/",
            self.booking_data(duration=31),
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("end_date", response.data)

    def test_pending_limit(self):
        self.authenticate(self.renter)

        for start in [10, 20, 30]:
            response = self.client.post(
                "/api/reservations/",
                self.booking_data(start=start),
                format="json",
            )

            self.assertEqual(response.status_code, 201)

        response = self.client.post(
            "/api/reservations/",
            self.booking_data(start=40),
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.assertEqual(
            Reservation.objects.filter(
                renter=self.renter,
                status=Reservation.Status.PENDING,
            ).count(),
            3,
        )

    def test_overlapping_pending_reservations(self):
        self.authenticate(self.renter)

        response = self.client.post(
            "/api/reservations/",
            self.booking_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        first_id = response.data["id"]

        self.authenticate(self.renter2)

        response = self.client.post(
            "/api/reservations/",
            self.booking_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        second_id = response.data["id"]

        self.authenticate(self.landlord)

        response = self.client.post(
            f"/api/reservations/{first_id}/confirm/"
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.post(
            f"/api/reservations/{second_id}/confirm/"
        )

        self.assertEqual(response.status_code, 400)

        self.authenticate(self.renter2)

        response = self.client.post(
            "/api/reservations/",
            self.booking_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_landlord_can_cancel_confirmed(self):
        reservation = self.make_reservation(
            Reservation.Status.CONFIRMED
        )

        self.authenticate(self.landlord)

        response = self.client.post(
            f"/api/reservations/{reservation.pk}/cancel/"
        )

        self.assertEqual(response.status_code, 200)

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.CANCELLED,
        )

    def test_renter_can_cancel_reservation(self):
        reservation = self.make_reservation(
            Reservation.Status.PENDING
        )

        self.authenticate(self.renter)

        response = self.client.post(
            f"/api/reservations/{reservation.pk}/cancel/"
        )

        self.assertEqual(response.status_code, 200)

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.CANCELLED,
        )

    def test_other_landlord_cannot_confirm(self):
        reservation = self.make_reservation(
            Reservation.Status.PENDING
        )

        self.authenticate(self.landlord2)

        response = self.client.post(
            f"/api/reservations/{reservation.pk}/confirm/"
        )

        self.assertEqual(response.status_code, 403)

    def test_reject_reservation(self):
        reservation = self.make_reservation(
            Reservation.Status.PENDING
        )

        self.authenticate(self.landlord)

        response = self.client.post(
            f"/api/reservations/{reservation.pk}/reject/"
        )

        self.assertEqual(response.status_code, 200)

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.REJECTED,
        )

    def test_price_is_preserved(self):
        reservation = self.make_reservation(
            Reservation.Status.CONFIRMED
        )

        self.authenticate(self.landlord)

        response = self.client.patch(
            f"/api/listings/{self.listing.pk}/",
            {"price": "1500.00"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.price_at_booking,
            Decimal("950.00"),
        )

    def test_reservation_visibility(self):
        reservation = self.make_reservation(
            Reservation.Status.CONFIRMED
        )

        self.authenticate(self.renter)

        response = self.client.get("/api/reservations/")
        self.assertEqual(response.status_code, 200)

        ids = [item["id"] for item in self.items(response)]
        self.assertIn(reservation.pk, ids)

        self.authenticate(self.renter2)

        response = self.client.get("/api/reservations/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.items(response)), 0)

        self.authenticate(self.landlord)

        response = self.client.get("/api/reservations/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.items(response)), 1)

    def test_expired_status(self):
        reservation = self.make_reservation(
            Reservation.Status.PENDING
        )

        Reservation.objects.filter(pk=reservation.pk).update(
            created_at=timezone.now() - timedelta(hours=25)
        )

        call_command("sync_reservation_statuses")

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.EXPIRED,
        )

    def test_completed_status(self):
        reservation = self.make_reservation(
            Reservation.Status.CONFIRMED
        )

        today = timezone.localdate()

        Reservation.objects.filter(pk=reservation.pk).update(
            start_date=today - timedelta(days=5),
            end_date=today - timedelta(days=1),
        )

        call_command("sync_reservation_statuses")

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.COMPLETED,
        )

        self.authenticate(self.renter)

        response = self.client.get(
            "/api/reservations/",
            {"status": "completed"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.items(response)), 1)
        self.assertEqual(
            self.items(response)[0]["id"],
            reservation.pk,
        )
