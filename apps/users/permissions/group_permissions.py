from rest_framework.permissions import BasePermission

from apps.users.repositories import UserRepository


class IsLandlord(BasePermission):
    message = "Only landlords can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.is_active
            and UserRepository.is_in_group(
                request.user, "Landlord"
            )
        )


class IsRenter(BasePermission):
    message = "Only renters can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.is_active
            and UserRepository.is_in_group(
                request.user, "Renter"
            )
        )
