from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import UserRole


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_user_role(sender, instance, created, **kwargs):
    default_role = UserRole.ROLE_ADMIN if instance.is_staff else UserRole.ROLE_USER
    if created:
        UserRole.objects.create(user=instance, role=default_role)
        return

    role_obj, _ = UserRole.objects.get_or_create(user=instance, defaults={"role": default_role})
    if instance.is_staff and role_obj.role != UserRole.ROLE_ADMIN:
        role_obj.role = UserRole.ROLE_ADMIN
        role_obj.save(update_fields=["role", "updated_at"])
