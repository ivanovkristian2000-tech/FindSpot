from django.db.models.deletion import ProtectedError
from rest_framework.exceptions import NotFound, ValidationError

from apps.listings.repositories import ListingRepository


class ListingService:

    @staticmethod
    def get_active_listings():
        return ListingRepository.get_active()

    @staticmethod
    def get_listing(listing_id):
        listing = ListingRepository.get_by_id(listing_id)

        if listing is None:
            raise NotFound("Listing not found.")

        return listing

    @staticmethod
    def get_public_listing(listing_id):
        listing = ListingService.get_listing(listing_id)

        if not listing.is_active:
            raise NotFound("Listing not found.")

        return listing

    @staticmethod
    def get_my_listings(owner):
        return ListingRepository.get_by_owner(owner)

    @staticmethod
    def create_listing(owner, validated_data):
        return ListingRepository.create(
            owner=owner,
            **validated_data
        )

    @staticmethod
    def update_listing(listing, validated_data):
        return ListingRepository.update(
            listing,
            **validated_data
        )

    @staticmethod
    def delete_listing(listing):
        try:
            ListingRepository.delete(listing)

        except ProtectedError as error:
            raise ValidationError({
                "detail": (
                    "Cannot delete a listing with related reservations. "
                    "Deactivate it instead."
                )
            }) from error
