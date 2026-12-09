from django.db.models import Count

from apps.listings.models import (
    SearchHistory,
    ListingViewHistory,
)


class HistoryRepository:

    @staticmethod
    def create_search(user, query):
        return SearchHistory.objects.create(
            user=user,
            query=query,
        )

    @staticmethod
    def create_view(user, listing):
        return ListingViewHistory.objects.create(
            user=user,
            listing=listing,
        )

    @staticmethod
    def get_search_history(user):
        return SearchHistory.objects.filter(
            user=user
        ).values(
            "id", "query", "created_at"
        )[:50]

    @staticmethod
    def get_view_history(user):
        return ListingViewHistory.objects.filter(
            user=user
        ).values(
            "id",
            "listing_id",
            "listing__title",
            "created_at",
        )[:50]

    @staticmethod
    def get_popular_searches():
        return (
            SearchHistory.objects
            .values("query")
            .annotate(count=Count("id"))
            .order_by("-count", "query")[:10]
        )
