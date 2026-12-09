from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.listings.serializers import ListingSerializer
from apps.listings.services import ListingService
from apps.users.permissions import IsLandlord
from apps.listings.services import HistoryService


class ListingListCreateView(APIView):

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsLandlord()]

        return [AllowAny()]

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
    