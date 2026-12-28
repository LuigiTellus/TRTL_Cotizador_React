from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

# NB - Inicio: Autenticación para pruebas REST
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
# NB - Fin: Autenticación para pruebas REST

# NB - Inicio: Herramientas de pruebas REST
from rest_framework import status
from rest_framework.test import APITestCase
# NB - Fin: Herramientas de pruebas REST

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

        # NB - Inicio: Pruebas automatizadas de API REST
# NB - Inicio: Pruebas automatizadas de API REST
class QuotationAPITests(APITestCase):

    def setUp(self):

         # NB - Inicio: Usuario de prueba REST
        self.user = get_user_model().objects.create_user(
            username="test_quotation_user",
        )
        # NB - Fin: Usuario de prueba REST

                # NB - Inicio: Permiso de consulta REST
        permission = Permission.objects.get(
            content_type__app_label="quotations",
            codename="view_quotation",
        )

        self.user.user_permissions.add(permission)
        # NB - Fin: Permiso de consulta REST

        # NB - Inicio: Autenticación de prueba REST
        self.client.force_authenticate(user=self.user)
        # NB - Fin: Autenticación de prueba REST

        self.url = "/api/quotations/"

        self.customer = Client.objects.create(
            name="Vitafoods",
            entry_date=date(2026, 1, 15),
        )

        self.exchange_rate = ExchangeRate.objects.create(
            source_currency="USD",
            target_currency="MXN",
            rate=Decimal("17.064000"),
            effective_date=date(2026, 9, 18),
        )

        self.quotation = Quotation.objects.create(
            name="Proyecto de prueba REST",
            client=self.customer,
            start_date=date(2026, 9, 18),
            end_date=date(2026, 10, 6),
            exchange_rate=self.exchange_rate,
            methodology=Quotation.Methodology.ASAP,
        )

    # NB - Inicio: Prueba de listado de cotizaciones
    def test_get_quotations(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            len(response.data),
            1,
        )

        self.assertEqual(
            response.data[0]["id"],
            self.quotation.id,
        )
    # NB - Fin: Prueba de listado de cotizaciones

     # NB - Inicio: Prueba de detalle de cotización
    def test_get_quotation_detail(self):
        response = self.client.get(
            f"{self.url}{self.quotation.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["id"],
            self.quotation.id,
        )

        self.assertEqual(
            response.data["name"],
            self.quotation.name,
        )
    # NB - Fin: Prueba de detalle de cotización

    # NB - Inicio: Prueba de filtro de búsqueda
    def test_filter_by_search(self):
        for search in [
            "Proyecto",
            "Vitafoods",
            "CLIENTE_INEXISTENTE_NB",
        ]:
            with self.subTest(search=search):
                response = self.client.get(
                    self.url,
                    {"search": search},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK,
                )

                expected_ids = (
                    []
                    if search == "CLIENTE_INEXISTENTE_NB"
                    else [self.quotation.id]
                )

                self.assertEqual(
                    [
                        item["id"]
                        for item in response.data
                    ],
                    expected_ids,
                )
    # NB - Fin: Prueba de filtro de búsqueda
        # NB - Inicio: Prueba de filtro de estado
    def test_filter_by_status(self):
        self.quotation.status = Quotation.Status.DRAFT
        self.quotation.save()

        for quotation_status in [
            Quotation.Status.DRAFT,
            Quotation.Status.APPROVED,
        ]:
            with self.subTest(status=quotation_status):
                response = self.client.get(
                    self.url,
                    {"status": quotation_status},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK,
                )

                expected_ids = (
                    [self.quotation.id]
                    if quotation_status == Quotation.Status.DRAFT
                    else []
                )

                self.assertEqual(
                    [
                        item["id"]
                        for item in response.data
                    ],
                    expected_ids,
                )
    # NB - Fin: Prueba de filtro de estado

        # NB - Inicio: Prueba de filtro de cliente
    def test_filter_by_client(self):
        other_customer = Client.objects.create(
            name="Otro cliente",
            entry_date=date(2026, 1, 15),
        )

        for customer_id in [
            self.customer.id,
            other_customer.id,
        ]:
            with self.subTest(client=customer_id):
                response = self.client.get(
                    self.url,
                    {"client": customer_id},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK,
                )

                expected_ids = (
                    [self.quotation.id]
                    if customer_id == self.customer.id
                    else []
                )

                self.assertEqual(
                    [
                        item["id"]
                        for item in response.data
                    ],
                    expected_ids,
                )
    # NB - Fin: Prueba de filtro de cliente

    # NB - Inicio: Prueba de filtro de metodología
    def test_filter_by_methodology(self):
        for methodology in Quotation.Methodology.values:

            with self.subTest(methodology=methodology):
                response = self.client.get(
                    self.url,
                    {"methodology": methodology},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK,
                )

                expected_ids = (
                    [self.quotation.id]
                    if methodology == Quotation.Methodology.ASAP
                    else []
                )

                self.assertEqual(
                    [
                        item["id"]
                        for item in response.data
                    ],
                    expected_ids,
                )
    # NB - Fin: Prueba de filtro de metodología

    # NB - Inicio: Prueba de combinación de filtros
    def test_combined_filters(self):
        filters = {
            "search": "Vitafoods",
            "status": Quotation.Status.DRAFT,
            "client": self.customer.id,
            "methodology": Quotation.Methodology.ASAP,
        }

        response = self.client.get(
            self.url,
            filters,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            [item["id"] for item in response.data],
            [self.quotation.id],
        )

        filters["status"] = Quotation.Status.APPROVED

        response = self.client.get(
            self.url,
            filters,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data,
            [],
        )
    # NB - Fin: Prueba de combinación de filtros

    # NB - Inicio: Prueba de parámetros inválidos
    def test_invalid_filters(self):
        invalid_filters = [
            ("client", "abc"),
            ("client", "0"),
            ("client", "-1"),
            ("client", "9223372036854775808"),
            ("status", "invalido"),
            ("methodology", "invalida"),
        ]

        for field, value in invalid_filters:

            with self.subTest(field=field, value=value):
                response = self.client.get(
                    self.url,
                    {field: value},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST,
                )

                self.assertIn(
                    field,
                    response.data,
                )
    # NB - Fin: Prueba de parámetros inválidos

    # NB - Inicio: Prueba de acceso sin autenticación
    def test_unauthenticated_access(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertIn(
            response.status_code,
            [
                status.HTTP_401_UNAUTHORIZED,
                status.HTTP_403_FORBIDDEN,
            ],
        )
    # NB - Fin: Prueba de acceso sin autenticación

    # NB - Inicio: Prueba de acceso sin permisos
    def test_access_without_permission(self):
        user_without_permission = (
            get_user_model().objects.create_user(
                username="test_user_without_permission",
            )
        )

        self.client.force_authenticate(
            user=user_without_permission,
        )

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
    # NB - Fin: Prueba de acceso sin permisos

# NB - Fin: Pruebas automatizadas de API REST