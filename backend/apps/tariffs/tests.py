from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.clients.models import Client

from .models import ExchangeRate, Tariff
from .services import (
    get_client_tariffs,
    get_current_exchange_rate,
)


class TariffTests(TestCase):
    def setUp(self):
        self.client = Client.objects.create(
            name="Vitafoods",
            entry_date=date(2026, 1, 15),
        )

        self.exchange_rate = ExchangeRate.objects.create(
            source_currency="USD",
            target_currency="MXN",
            rate=Decimal("17.064000"),
            effective_date=date(2026, 12, 21),
        )

        self.tariff = Tariff.objects.create(
            client=self.client,
            concept_type=Tariff.ConceptType.MODULE,
            concept="FI",
            hourly_rate_usd=Decimal("100.00"),
            exchange_rate=self.exchange_rate,
        )

    def test_current_exchange_rate(self):
        current_rate = get_current_exchange_rate(
            effective_date=date(2026, 12, 21),
        )

        self.assertEqual(
            current_rate,
            self.exchange_rate,
        )

    def test_calculate_hourly_rate_mxn(self):
        self.assertEqual(
            self.tariff.hourly_rate_mxn,
            Decimal("1706.40"),
        )

    def test_reject_invalid_hourly_rate(self):
        tariff = Tariff(
            client=self.client,
            concept="ABAP",
            hourly_rate_usd=Decimal("0.00"),
            exchange_rate=self.exchange_rate,
        )

        with self.assertRaises(ValidationError):
            tariff.full_clean()

    def test_get_active_client_tariffs(self):
        results = list(
            get_client_tariffs(self.client)
        )

        self.assertEqual(
            results,
            [self.tariff],
        )