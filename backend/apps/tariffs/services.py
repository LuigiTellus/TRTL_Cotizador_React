from django.utils import timezone

from .models import ExchangeRate, Tariff


def get_current_exchange_rate(
    source_currency="USD",
    target_currency="MXN",
    effective_date=None,
):
    selected_date = effective_date or timezone.localdate()

    return (
        ExchangeRate.objects
        .filter(
            source_currency=source_currency,
            target_currency=target_currency,
            effective_date__lte=selected_date,
            active=True,
        )
        .order_by("-effective_date", "-created_at")
        .first()
    )


def get_client_tariffs(client, active_only=True):
    tariffs = (
        Tariff.objects
        .filter(client=client)
        .select_related("client", "exchange_rate")
    )

    if active_only:
        tariffs = tariffs.filter(active=True)

    return tariffs