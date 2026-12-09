from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from drf_spectacular.utils import OpenApiParameter

from apps.listings.serializers import ListingSerializer
from apps.listings.services import ListingService
from apps.users.permissions import IsLandlord
from apps.listings.services import HistoryService


class ListingListCreateView(APIView):

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsLandlord()]

        return [AllowAny()]

    @extend_schema(
        operation_id="listings_list",
        parameters=[
            OpenApiParameter("search", str),
            OpenApiParameter("city", str),
            OpenApiParameter("district", str),
            OpenApiParameter("min_price", float),
            OpenApiParameter("max_price", float),
            OpenApiParameter("min_rooms", int),
            OpenApiParameter("property_type", str),
            OpenApiParameter("ordering", str),
        ],
        responses=ListingSerializer(many=True),
    )
    def get(self, request):
        listings = ListingService.get_active_listings(
            request.query_params
        )

        serializer = ListingSerializer(
            listings,
            many=True
        )

        HistoryService.record_search(
            request.user,
            request.query_params.get("search"),
        )

        return Response(serializer.data)

    @extend_schema(
        request=ListingSerializer,
        responses={201: ListingSerializer},
    )
    def post(self, request):
        serializer = ListingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        listing = ListingService.create_listing(
            owner=request.user,
            validated_data=serializer.validated_data
        )

        return Response(
            ListingSerializer(listing).data,
            status=status.HTTP_201_CREATED
        )
    