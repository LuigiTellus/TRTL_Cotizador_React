from django.contrib import admin

from .models import Area, Position, TeamMember


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "name",
        "active",
    )

    list_filter = ("active",)

    search_fields = (
        "code",
        "name",
        "description",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "area",
        "active",
    )

    list_filter = (
        "active",
        "area",
    )

    search_fields = (
        "name",
        "area__code",
        "area__name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "position",
        "manager",
        "available",
        "weekly_capacity_hours",
        "active",
    )

    list_filter = (
        "available",
        "active",
        "position__area",
        "position",
    )

    search_fields = (
        "user__username",
        "user__first_name",
        "user__last_name",
        "user__email",
        "position__name",
        "position__area__name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )