from .models import UserRole


def get_user_role(user):
    if not user or not user.is_authenticated:
        return None
    role_obj = getattr(user, "role_assignment", None)
    if role_obj:
        return role_obj.role
    return UserRole.ROLE_ADMIN if user.is_staff else UserRole.ROLE_USER


def has_admin_role(user):
    return get_user_role(user) == UserRole.ROLE_ADMIN
