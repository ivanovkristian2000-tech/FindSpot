from decimal import Decimal

from apps.listings.models import Listing

from .base import BaseAPITestCase


class ListingAPITests(BaseAPITestCase):

    def listing_data(self):
        return {
            "title": "Second apartment",
            "description": "Comfortable apartment",
            "city": "Hamburg",
            "district": "Altona",
            "address": "Teststraße 20",
            "postal_code": "22765",
            "unit": "Apartment B",
            "price": "650.00",
            "rooms": 2,
            "property_type": "apartment",
            "floor": 1,
            "has_balcony": False,
            "is_active": True,
        }

    def test_public_list(self):
        response = self.client.get("/api/listings/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.items(response)), 1)

    def test_landlord_can_create_listing(self):
        self.authenticate(self.landlord)

        response = self.client.post(
            "/api/listings/",
            self.listing_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["owner"], self.landlord.pk)

    def test_renter_cannot_create_listing(self):
        self.authenticate(self.renter)

        response = self.client.post(
            "/api/listings/",
            self.listing_data(),
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_owner_can_update_listing(self):
        self.authenticate(self.landlord)

        response = self.client.patch(
            f"/api/listings/{self.listing.pk}/",
            {"price": "1200.00"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.listing.refresh_from_db()

        self.assertEqual(
            self.listing.price,
            Decimal("1200.00"),
        )

    def test_other_landlord_cannot_update_listing(self):
        self.authenticate(self.landlord2)

        response = self.client.patch(
            f"/api/listings/{self.listing.pk}/",
            {"price": "100.00"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_inactive_listing_visibility(self):
        self.authenticate(self.landlord)

        url = f"/api/listings/{self.listing.pk}/"

        response = self.client.patch(
            url,
            {"is_active": False},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

        self.authenticate(self.landlord2)

        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

        self.authenticate(None)

        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

        response = self.client.get("/api/listings/")
        self.assertEqual(len(self.items(response)), 0)

    def test_delete_listing(self):
        self.authenticate(self.landlord)

        url = f"/api/listings/{self.listing.pk}/"

        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)

        self.authenticate(None)

        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_search_filter_and_ordering(self):
        Listing.objects.create(
            owner=self.landlord2,
            **self.listing_data(),
        )

        response = self.client.get(
            "/api/listings/",
            {"search": "balcony"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.items(response)), 1)

        response = self.client.get(
            "/api/listings/",
            {"max_price": 700},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.items(response)), 1)

        response = self.client.get(
            "/api/listings/",
            {"ordering": "price"},
        )

        self.assertEqual(response.status_code, 200)

        prices = [
            Decimal(item["price"])
            for item in self.items(response)
        ]

        self.assertEqual(
            prices,
            [Decimal("650.00"), Decimal("950.00")],
        )

        response = self.client.get(
            "/api/listings/",
            {"min_price": 1500, "max_price": 500},
        )

        self.assertEqual(response.status_code, 400)
