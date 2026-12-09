from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.reviews.serializers import ReviewSerializer
from apps.reviews.services import ReviewService


class ReviewListView(APIView):

    permission_classes = [AllowAny]

    @extend_schema(
        responses=ReviewSerializer(many=True),
    )
    def get(self, request, listing_id):
        reviews = ReviewService.get_reviews(
            listing_id=listing_id,
            user=request.user,
        )

        serializer = ReviewSerializer(
            reviews,
            many=True,
        )

        return Response(serializer.data)
