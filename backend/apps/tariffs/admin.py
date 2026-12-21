from django.contrib import admin

from .models import ExchangeRate, Tariff


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = (
        "source_currency",
        "target_currency",
        "rate",
        "effective_date",
        "active",
    )

    list_filter = (
        "active",
        "source_currency",
        "target_currency",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = (
        "client",
        "concept_type",
        "concept",
        "hourly_rate_usd",
        "hourly_rate_mxn_display",
        "active",
    )

    list_filter = (
        "concept_type",
        "active",
    )

    search_fields = (
        "client__name",
        "concept",
    )

    list_select_related = (
        "client",
        "exchange_rate",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    @admin.display(
        description="Tarifa MXN por hora"
    )
    def hourly_rate_mxn_display(self, tariff):
        return tariff.hourly_rate_mxn