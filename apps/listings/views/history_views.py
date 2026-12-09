from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.listings.services import HistoryService


class SearchHistoryView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        history = HistoryService.get_search_history(
            request.user
        )

        return Response(list(history))


class ListingViewHistoryView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        history = HistoryService.get_view_history(
            request.user
        )

        return Response(list(history))


class PopularSearchView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):
        searches = HistoryService.get_popular_searches()

        return Response(list(searches))
