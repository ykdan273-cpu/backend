from rest_framework.permissions import SAFE_METHODS, BasePermission

from .roles import has_admin_role


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and has_admin_role(request.user))


class IsAdminOrOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user and request.user.is_authenticated and has_admin_role(request.user):
            return True
        return bool(request.user and obj.user_id == request.user.id)
