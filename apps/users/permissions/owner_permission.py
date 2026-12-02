from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    message = "You are not the owner of this object."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.is_active
        )

    def has_object_permission(self, request, view, obj):
        return (
            self.has_permission(request, view)
            and obj.owner_id == request.user.id
        )
