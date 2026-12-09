from apps.listings.repositories import HistoryRepository


class HistoryService:

    @staticmethod
    def record_search(user, query):
        query = " ".join((query or "").split()).lower()

        if not query or len(query) > 255:
            return

        HistoryRepository.create_search(
            user=user if user.is_authenticated else None,
            query=query,
        )

    @staticmethod
    def record_view(user, listing):
        if not listing.is_active:
            return

        HistoryRepository.create_view(
            user=user if user.is_authenticated else None,
            listing=listing,
        )

    @staticmethod
    def get_search_history(user):
        return HistoryRepository.get_search_history(user)

    @staticmethod
    def get_view_history(user):
        return HistoryRepository.get_view_history(user)

    @staticmethod
    def get_popular_searches():
        return HistoryRepository.get_popular_searches()
