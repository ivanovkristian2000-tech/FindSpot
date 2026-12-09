from rest_framework import status
from rest_framework.permissions import AllowAny, SAFE_METHODS
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.listings.serializers import ListingSerializer
from apps.listings.services import ListingService
from apps.users.permissions import IsLandlord, IsOwner
from apps.listings.services import HistoryService


class ListingDetailView(APIView):

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]

        return [IsLandlord(), IsOwner()]

    @extend_schema(responses=ListingSerializer)
    def get(self, request, pk):
        listing = ListingService.get_public_listing(
            pk, request.user
        )

        HistoryService.record_view(request.user, listing)

        serializer = ListingSerializer(listing)

        return Response(serializer.data)

    @extend_schema(request=ListingSerializer, responses=ListingSerializer)
    def put(self, request, pk):
        return self._update(request, pk, partial=False)

    @extend_schema(request=ListingSerializer, responses=ListingSerializer)
    def patch(self, request, pk):
        return self._update(request, pk, partial=True)

    def _update(self, request, pk, partial):
        listing = ListingService.get_listing(pk)

        self.check_object_permissions(request, listing)

        serializer = ListingSerializer(
            listing,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(raise_exception=True)

        listing = ListingService.update_listing(
            listing,
            serializer.validated_data
        )

        return Response(ListingSerializer(listing).data)

    @extend_schema(request=None, responses={204: None})
    def delete(self, request, pk):
        listing = ListingService.get_listing(pk)

        self.check_object_permissions(request, listing)

        ListingService.delete_listing(listing)

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )