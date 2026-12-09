from apps.listings.models import Listing
from django.db.models import Count


class ListingRepository:

    @staticmethod
    def get_active():
        return Listing.objects.filter(is_active=True).annotate(views_count=Count("view_history"))


    @staticmethod
    def get_by_id(listing_id):
        return Listing.objects.filter(id=listing_id).first()

    @staticmethod
    def get_by_owner(owner):
        return Listing.objects.filter(owner=owner)

    @staticmethod
    def create(owner, **data):
        return Listing.objects.create(owner=owner, **data)

    @staticmethod
    def update(listing, **data):
        for field, value in data.items():
            setattr(listing, field, value)

        if data:
            listing.save(
                update_fields=[*data.keys(), "updated_at"]
            )

        return listing

    @staticmethod
    def delete(listing):
        listing.delete()
