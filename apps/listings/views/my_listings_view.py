from rest_framework.response import Response
from rest_framework.views import APIView

from apps.listings.serializers import ListingSerializer
from apps.listings.services import ListingService
from apps.users.permissions import IsLandlord


class MyListingsView(APIView):
    permission_classes = [IsLandlord]

    def get(self, request):
        listings = ListingService.get_my_listings(
            request.user
        )

        serializer = ListingSerializer(
            listings,
            many=True
        )

        return Response(serializer.data)
