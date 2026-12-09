from datetime import timedelta

from django.utils import timezone

from apps.reservations.models import Reservation

from .base import BaseAPITestCase


class ReviewAPITests(BaseAPITestCase):

    def test_review_deadline(self):
        today = timezone.localdate()

        Reservation.objects.filter(
            pk=self.reservation.pk
        ).update(
            start_date=today - timedelta(days=40),
            end_date=today - timedelta(days=31),
        )

        self.authenticate(self.renter)

        response = self.client.post(
            "/api/reviews/",
            self.review_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("30 days", str(response.data))

    def setUp(self):
        self.reservation = self.make_reservation(
            Reservation.Status.COMPLETED
        )

        today = timezone.localdate()

        Reservation.objects.filter(
            pk=self.reservation.pk
        ).update(
            start_date=today - timedelta(days=5),
            end_date=today - timedelta(days=1),
        )

    def review_data(self):
        return {
            "reservation": self.reservation.pk,
            "rating": 5,
            "comment": "Beautiful apartment!",
        }

    def test_create_review(self):
        self.authenticate(self.renter)

        response = self.client.post(
            "/api/reviews/",
            self.review_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["rating"], 5)

    def test_duplicate_review(self):
        self.authenticate(self.renter)

        for expected_status in [201, 400]:
            response = self.client.post(
                "/api/reviews/",
                self.review_data(),
                format="json",
            )

            self.assertEqual(
                response.status_code,
                expected_status,
            )

    def test_uncompleted_reservation(self):
        reservation = self.make_reservation(
            Reservation.Status.PENDING
        )

        self.authenticate(self.renter)

        data = self.review_data()
        data["reservation"] = reservation.pk

        response = self.client.post(
            "/api/reviews/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_other_renter_cannot_review(self):
        self.authenticate(self.renter2)

        response = self.client.post(
            "/api/reviews/",
            self.review_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_invalid_rating(self):
        self.authenticate(self.renter)

        for rating in [0, 6]:
            with self.subTest(rating=rating):
                data = self.review_data()
                data["rating"] = rating

                response = self.client.post(
                    "/api/reviews/",
                    data,
                    format="json",
                )

                self.assertEqual(response.status_code, 400)

    def test_public_reviews(self):
        self.authenticate(self.renter)

        response = self.client.post(
            "/api/reviews/",
            self.review_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        self.authenticate(None)

        response = self.client.get(
            f"/api/reviews/listing/{self.listing.pk}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.items(response)), 1)
