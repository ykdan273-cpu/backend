from django.contrib import admin

from .models import Booking, UserRole, Workshop
from .roles import has_admin_role


@admin.register(Workshop)
class WorkshopAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "duration_minutes", "participants_limit", "created_by")
    search_fields = ("title",)
    readonly_fields = ("created_by", "created_at", "updated_at")
    fields = ("title", "duration_minutes", "participants_limit", "created_by", "created_at", "updated_at")

    def save_model(self, request, obj, form, change):
        if not obj.pk or not obj.created_by_id:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        return bool(request.user and request.user.is_authenticated and has_admin_role(request.user))

    def has_change_permission(self, request, obj=None):
        return bool(request.user and request.user.is_authenticated and has_admin_role(request.user))

    def has_delete_permission(self, request, obj=None):
        return bool(request.user and request.user.is_authenticated and has_admin_role(request.user))


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "workshop", "created_at")
    search_fields = ("user__username", "workshop__title")
    list_filter = ("created_at",)


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "role", "updated_at")
    search_fields = ("user__username", "role")
    list_filter = ("role",)

# Register your models here.
