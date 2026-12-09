from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.reviews.serializers import ReviewSerializer
from apps.reviews.services import ReviewService
from apps.users.permissions import IsRenter


class ReviewCreateView(APIView):

    permission_classes = [IsRenter]

    @extend_schema(
        request=ReviewSerializer,
        responses={201: ReviewSerializer},
    )
    def post(self, request):
        serializer = ReviewSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        review = ReviewService.create_review(
            user=request.user,
            validated_data=serializer.validated_data,
        )

        return Response(
            ReviewSerializer(review).data,
            status=status.HTTP_201_CREATED,
        )
