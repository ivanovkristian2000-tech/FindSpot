from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from apps.users.models import User


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                lookup="iexact"
            )
        ]
    )

    first_name = serializers.CharField(max_length=150)

    last_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True
    )

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )

    role = serializers.ChoiceField(
        choices=["Renter", "Landlord"],
        write_only=True
    )

    def validate_email(self, value):
        return value.lower()

    def validate(self, attrs):
        user = User(
            email=attrs["email"],
            first_name=attrs["first_name"],
            last_name=attrs.get("last_name", "")
        )

        try:
            validate_password(attrs["password"], user)
        except ValidationError as error:
            raise serializers.ValidationError(
                {"password": error.messages}
            )

        return attrs
