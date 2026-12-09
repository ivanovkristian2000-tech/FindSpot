from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from apps.reservations.serializers import ReservationSerializer
from apps.reservations.services import ReservationService
from apps.users.permissions import IsLandlord, IsRenter


class ReservationActionView(APIView):

    def get_permissions(self):
        if self.kwargs.get("action") == "cancel":
            return [(IsRenter | IsLandlord)()]

        return [IsLandlord()]

    @extend_schema(
        request=None,
        responses={200: ReservationSerializer},
    )
    def post(self, request, pk, action):
        reservation = ReservationService.change_status(
            user=request.user,
            reservation_id=pk,
            action=action,
        )

        return Response(
            ReservationSerializer(reservation).data
        )