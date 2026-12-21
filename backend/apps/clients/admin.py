from django.contrib import admin

from .models import Client


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "status",
        "entry_date",
        "created_at",
    )

    list_filter = (
        "status",
        "entry_date",
    )

    search_fields = (
        "name",
        "comment",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("name",)