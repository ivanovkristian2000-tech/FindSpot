from apps.reviews.models import Review


class ReviewRepository:

    @staticmethod
    def exists_for_reservation(reservation):
        return Review.objects.filter(
            reservation=reservation
        ).exists()

    @staticmethod
    def get_for_listing(listing_id):
        return Review.objects.filter(
            reservation__listing_id=listing_id
        ).select_related(
            "reservation"
        ).order_by("-created_at")

    @staticmethod
    def create(**data):
        return Review.objects.create(**data)
