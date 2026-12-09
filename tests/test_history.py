from apps.listings.models import Listing

from .base import BaseAPITestCase


class HistoryAPITests(BaseAPITestCase):

    def test_search_history(self):
        self.authenticate(self.renter)

        response = self.client.get(
            "/api/listings/",
            {"search": "Hamburg"},
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            "/api/listings/history/search/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["query"], "hamburg")

        self.authenticate(self.renter2)

        response = self.client.get(
            "/api/listings/history/search/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_view_history(self):
        self.authenticate(self.renter)

        response = self.client.get(
            f"/api/listings/{self.listing.pk}/"
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            "/api/listings/history/views/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data[0]["listing_id"],
            self.listing.pk,
        )

        self.authenticate(self.renter2)

        response = self.client.get(
            "/api/listings/history/views/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_popular_searches(self):
        for query in ["Hamburg", "HAMBURG", "Berlin"]:
            response = self.client.get(
                "/api/listings/",
                {"search": query},
            )
            self.assertEqual(response.status_code, 200)

        response = self.client.get(
            "/api/listings/popular-searches/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["query"], "hamburg")
        self.assertEqual(response.data[0]["count"], 2)

    def test_popular_listings(self):
        second_listing = Listing.objects.create(
            owner=self.landlord2,
            title="Second apartment",
            description="Test apartment",
            city="Hamburg",
            district="Altona",
            address="Teststraße 50",
            postal_code="22765",
            unit="Apartment B",
            price="700.00",
            rooms=2,
            property_type="apartment",
            floor=1,
            has_balcony=False,
            is_active=True,
        )

        for _ in range(3):
            response = self.client.get(
                f"/api/listings/{second_listing.pk}/"
            )
            self.assertEqual(response.status_code, 200)

        response = self.client.get(
            "/api/listings/",
            {"ordering": "-views_count"},
        )

        self.assertEqual(response.status_code, 200)

        ids = [
            item["id"] for item in self.items(response)
        ]

        self.assertEqual(
            ids,
            [second_listing.pk, self.listing.pk],
        )
