from django.contrib import admin

from .models import (
    SapModule,
    FunctionalActivity,
    Methodology,
    MethodologyPhase,
)


class BaseCatalogAdmin(admin.ModelAdmin):

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SapModule)
class SapModuleAdmin(BaseCatalogAdmin):
    list_display = ("code", "name", "active")
    search_fields = ("code", "name", "description")
    list_filter = ("active",)
    list_editable = ("active",)


@admin.register(FunctionalActivity)
class FunctionalActivityAdmin(BaseCatalogAdmin):
    list_display = (
        "code",
        "name",
        "module",
        "suggested_hours",
        "active",
    )

    search_fields = (
        "code",
        "name",
        "description",
        "module__code",
    )

    list_filter = ("module", "active")
    list_editable = ("active",)
    list_select_related = ("module",)


@admin.register(Methodology)
class MethodologyAdmin(BaseCatalogAdmin):
    list_display = ("code", "name", "active")
    search_fields = ("code", "name", "description")
    list_filter = ("active",)
    list_editable = ("active",)


@admin.register(MethodologyPhase)
class MethodologyPhaseAdmin(BaseCatalogAdmin):
    list_display = (
        "methodology",
        "sequence",
        "code",
        "name",
        "active",
    )

    search_fields = (
        "code",
        "name",
        "methodology__name",
    )

    list_filter = ("methodology", "active")
    list_editable = ("active",)
    list_select_related = ("methodology",)