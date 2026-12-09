from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.reservations.serializers import ReservationSerializer
from apps.reservations.services import ReservationService
from apps.users.permissions import IsRenter


class ReservationListCreateView(APIView):

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsRenter()]

        return [IsAuthenticated()]

    @extend_schema(
        responses=ReservationSerializer(many=True),
    )
    def get(self, request):
        reservations = ReservationService.get_reservations(
            request.user,
            status=request.query_params.get("status"),
        )

        serializer = ReservationSerializer(
            reservations, many=True
        )

        return Response(serializer.data)

    @extend_schema(
        request=ReservationSerializer,
        responses={201: ReservationSerializer},
    )
    def post(self, request):
        serializer = ReservationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reservation = ReservationService.create_reservation(
            renter=request.user,
            validated_data=serializer.validated_data,
        )

        return Response(
            ReservationSerializer(reservation).data,
            status=status.HTTP_201_CREATED,
        )
