from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from drf_spectacular.utils import inline_serializer

from rest_framework.response import Response
from rest_framework.views import APIView

from apps.listings.services import HistoryService


class SearchHistoryView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses=inline_serializer(
            name="SearchHistoryResponse",
            many=True,
            fields={
                "id": serializers.IntegerField(),
                "query": serializers.CharField(),
                "created_at": serializers.DateTimeField(),
            },
        ),
    )
    def get(self, request):
        history = HistoryService.get_search_history(
            request.user
        )

        return Response(list(history))


class ListingViewHistoryView(APIView):

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses=inline_serializer(
            name="ListingViewHistoryResponse",
            many=True,
            fields={
                "id": serializers.IntegerField(),
                "listing_id": serializers.IntegerField(),
                "listing__title": serializers.CharField(),
                "created_at": serializers.DateTimeField(),
            },
        ),
    )
    def get(self, request):
        history = HistoryService.get_view_history(
            request.user
        )

        return Response(list(history))


class PopularSearchView(APIView):

    permission_classes = [AllowAny]

    @extend_schema(
        responses=inline_serializer(
            name="PopularSearchResponse",
            many=True,
            fields={
                "query": serializers.CharField(),
                "count": serializers.IntegerField(),
            },
        ),
    )
    def get(self, request):
        searches = HistoryService.get_popular_searches()

        return Response(list(searches))
