from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.clients.models import Client
from apps.tariffs.models import (
    ExchangeRate,
    Tariff,
)

from .models import (
    Quotation,
    QuotationResource,
)
from .services import (
    calculate_business_days,
    get_quotations,
    initialize_methodology_phases,
    recalculate_quotation,
    validate_quotation_plan,
)


class QuotationTests(TestCase):
    def setUp(self):
        self.client = Client.objects.create(
            name="Vitafoods",
            entry_date=date(2026, 1, 15),
        )

        self.exchange_rate = (
            ExchangeRate.objects.create(
                source_currency="USD",
                target_currency="MXN",
                rate=Decimal("17.064000"),
                effective_date=date(
                    2026,
                    9,
                    18,
                ),
            )
        )

        self.tariff = Tariff.objects.create(
            client=self.client,
            concept_type=(
                Tariff.ConceptType.MODULE
            ),
            concept="FI",
            hourly_rate_usd=(
                Decimal("100.00")
            ),
            exchange_rate=self.exchange_rate,
        )

        self.quotation = (
            Quotation.objects.create(
                name="Proyecto de prueba",
                client=self.client,
                start_date=date(
                    2026,
                    9,
                    18,
                ),
                end_date=date(
                    2026,
                    10,
                    6,
                ),
                exchange_rate=(
                    self.exchange_rate
                ),
                discount_type=(
                    Quotation
                    .DiscountType
                    .PERCENTAGE
                ),
                discount_value=(
                    Decimal("10.00")
                ),
                methodology=(
                    Quotation
                    .Methodology
                    .ASAP
                ),
            )
        )

        self.resource = (
            QuotationResource.objects.create(
                quotation=self.quotation,
                tariff=self.tariff,
                resource_number=1,
                selected_days=[
                    1,
                    2,
                    3,
                    4,
                ],
            )
        )

    def test_calculate_business_days(self):
        business_days = (
            calculate_business_days(
                date(2026, 9, 18),
                date(2026, 10, 6),
            )
        )

        self.assertEqual(
            business_days,
            13,
        )

    def test_resource_calculations(self):
        self.assertEqual(
            self.resource.concept,
            "FI",
        )

        self.assertEqual(
            self.resource.days,
            4,
        )

        self.assertEqual(
            self.resource.hours,
            32,
        )

        self.assertEqual(
            self.resource.hourly_rate_mxn,
            Decimal("1706.40"),
        )

        self.assertEqual(
            self.resource.total_usd,
            Decimal("3200.00"),
        )

        self.assertEqual(
            self.resource.total_mxn,
            Decimal("54604.80"),
        )

    def test_recalculate_percentage_discount(
        self,
    ):
        recalculate_quotation(
            self.quotation
        )

        self.quotation.refresh_from_db()

        self.assertEqual(
            self.quotation.business_days,
            13,
        )

        self.assertEqual(
            self.quotation.estimated_usd,
            Decimal("3200.00"),
        )

        self.assertEqual(
            self.quotation.estimated_mxn,
            Decimal("54604.80"),
        )

        self.assertEqual(
            self.quotation.discount_usd,
            Decimal("320.00"),
        )

        self.assertEqual(
            self.quotation.discount_mxn,
            Decimal("5460.48"),
        )

        self.assertEqual(
            self.quotation.final_usd,
            Decimal("2880.00"),
        )

        self.assertEqual(
            self.quotation.final_mxn,
            Decimal("49144.32"),
        )

    def test_recalculate_fixed_discount(self):
        self.quotation.discount_type = (
            Quotation.DiscountType.FIXED
        )

        self.quotation.discount_value = (
            Decimal("1000.00")
        )

        self.quotation.save()

        recalculate_quotation(
            self.quotation
        )

        self.quotation.refresh_from_db()

        self.assertEqual(
            self.quotation.discount_mxn,
            Decimal("1000.00"),
        )

        self.assertEqual(
            self.quotation.final_mxn,
            Decimal("53604.80"),
        )

    def test_initialize_asap_phases(self):
        phases = list(
            initialize_methodology_phases(
                self.quotation
            )
        )

        percentage_total = sum(
            (
                phase.percentage
                for phase in phases
            ),
            Decimal("0.00"),
        )

        self.assertEqual(
            len(phases),
            5,
        )

        self.assertEqual(
            percentage_total,
            Decimal("100.00"),
        )

        self.assertEqual(
            phases[0].name,
            (
                "Fase 1: Preparación "
                "del proyecto"
            ),
        )

    def test_validate_complete_plan(self):
        recalculate_quotation(
            self.quotation
        )

        phases = list(
            initialize_methodology_phases(
                self.quotation
            )
        )

        planned_days = [
            [1, 2, 3],
            [4, 5, 6],
            [7, 8],
            [9, 10],
            [11, 12, 13],
        ]

        for phase, selected_days in zip(
            phases,
            planned_days,
        ):
            phase.selected_days = (
                selected_days
            )
            phase.save()

        self.assertTrue(
            validate_quotation_plan(
                self.quotation
            )
        )

    def test_reject_incomplete_plan(self):
        recalculate_quotation(
            self.quotation
        )

        initialize_methodology_phases(
            self.quotation
        )

        with self.assertRaises(
            ValidationError
        ):
            validate_quotation_plan(
                self.quotation
            )

    def test_filter_quotations(self):
        results = list(
            get_quotations(
                search="Proyecto",
                status=(
                    Quotation.Status.DRAFT
                ),
                client=self.client,
            )
        )

        self.assertEqual(
            results,
            [self.quotation],
        )