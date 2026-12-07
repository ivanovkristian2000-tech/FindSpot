from django.db.models.deletion import ProtectedError
from rest_framework.exceptions import NotFound, ValidationError

from apps.listings.repositories import ListingRepository
from apps.listings.filters import ListingFilter


class ListingService:

    @staticmethod
    def get_active_listings(query_params=None):
        queryset = ListingRepository.get_active()

        listing_filter = ListingFilter(
            data=query_params if query_params is not None else {},
            queryset=queryset
        )

        if not listing_filter.is_valid():
            raise ValidationError({
                field: list(errors)
                for field, errors in listing_filter.errors.items()
            })

        data = listing_filter.form.cleaned_data

        min_price = data.get("min_price")
        max_price = data.get("max_price")

        if min_price is not None and max_price is not None:
            if min_price > max_price:
                raise ValidationError({
                    "min_price": "Cannot exceed max_price."
                })

        min_rooms = data.get("min_rooms")
        max_rooms = data.get("max_rooms")

        if min_rooms is not None and max_rooms is not None:
            if min_rooms > max_rooms:
                raise ValidationError({
                    "min_rooms": "Cannot exceed max_rooms."
                })

        return listing_filter.qs

    @staticmethod
    def get_listing(listing_id):
        listing = ListingRepository.get_by_id(listing_id)

        if listing is None:
            raise NotFound("Listing not found.")

        return listing

    @staticmethod
    def get_public_listing(listing_id, user):
        listing = ListingService.get_listing(listing_id)

        if not listing.is_active:
            if not user.is_authenticated or listing.owner_id != user.id:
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
