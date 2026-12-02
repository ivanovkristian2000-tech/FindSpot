from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.serializers import LoginSerializer
from apps.users.services import UserService


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        tokens = UserService.login(serializer.validated_data)

        return Response(
            tokens,
            status=status.HTTP_200_OK
        )
