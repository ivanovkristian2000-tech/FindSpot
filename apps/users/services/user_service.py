from django.db import transaction
from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework.exceptions import ValidationError

from apps.users.repositories import UserRepository


class UserService:

    @staticmethod
    @transaction.atomic
    def register(validated_data):
        data = validated_data.copy()

        role = data.pop("role")

        group = UserRepository.get_group(role)
        user = UserRepository.create_user(**data)

        UserRepository.add_to_group(user, group)

        return user

    @staticmethod
    def login(validated_data):
        user = authenticate(
            email=validated_data["email"],
            password=validated_data["password"]
        )

        if user is None or not user.is_active:
            raise AuthenticationFailed("Invalid email or password.")

        refresh = RefreshToken.for_user(user)

        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }

    @staticmethod
    def logout(validated_data):
        try:
            refresh = RefreshToken(validated_data["refresh"])
            refresh.blacklist()

        except TokenError as error:
            raise ValidationError(
                {"refresh": "Invalid or expired token."}
            ) from error
