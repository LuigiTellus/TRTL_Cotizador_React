from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        "code",
        "username",
        "first_name",
        "last_name",
        "email",
        "get_area",
        "get_manager",
        "is_active",
        "is_staff",
    )

    search_fields = (
        "code",
        "username",
        "first_name",
        "last_name",
        "email",
    )

    list_filter = (
        "is_active",
        "is_staff",
        "is_superuser",
        "groups",
    )

    readonly_fields = (
        "code",
        "get_area",
        "get_manager",
    )

    fieldsets = UserAdmin.fieldsets + (
        ("Identificación", {
            "fields": ("code",),
        }),
        ("Organización", {
            "fields": ("get_area", "get_manager"),
        }),
    )

    ordering = ("username",)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            "team_profile__position__area",
            "team_profile__manager__user",
        )

    @admin.display(description="Área")
    def get_area(self, obj):
        profile = getattr(obj, "team_profile", None)

        if profile:
            return profile.position.area.name

        return "N/A"

    @admin.display(description="Jefe directo")
    def get_manager(self, obj):
        profile = getattr(obj, "team_profile", None)

        if profile and profile.manager:
            return str(profile.manager.user)

        return "N/A"