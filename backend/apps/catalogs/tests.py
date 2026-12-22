from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.test import TestCase

from .models import (
    SapModule,
    FunctionalActivity,
    Methodology,
    MethodologyPhase,
)

from .services import (
    get_active_modules,
    get_active_functional_activities,
    get_active_methodologies,
    get_active_methodology_phases,
)


class CatalogTests(TestCase):

    def setUp(self):
        self.module = SapModule.objects.create(
            code="FI",
            name="Finanzas",
        )

        self.activity = FunctionalActivity.objects.create(
            module=self.module,
            code="FI-001",
            name="Configuración contable",
            suggested_hours=Decimal("8.00"),
        )

        self.methodology = Methodology.objects.create(
            code="ACTIVATE",
            name="SAP Activate",
        )

        self.phase = MethodologyPhase.objects.create(
            methodology=self.methodology,
            code="PREPARE",
            name="Preparación",
            sequence=1,
        )

    def test_active_modules(self):
        SapModule.objects.create(
            code="MM",
            name="Materiales",
            active=False,
        )

        self.assertEqual(
            list(get_active_modules()),
            [self.module],
        )

    def test_unique_module_code(self):
        duplicate = SapModule(
            code="FI",
            name="Duplicado",
        )

        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_active_functional_activities(self):
        FunctionalActivity.objects.create(
            module=self.module,
            code="FI-002",
            name="Actividad inactiva",
            active=False,
        )

        self.assertEqual(
            list(get_active_functional_activities("FI")),
            [self.activity],
        )

    def test_inactive_module_excludes_activities(self):
        self.module.active = False
        self.module.save()

        self.assertFalse(
            get_active_functional_activities("FI").exists()
        )

        self.assertTrue(
            FunctionalActivity.objects.filter(
                pk=self.activity.pk
            ).exists()
        )

    def test_reject_negative_hours(self):
        self.activity.suggested_hours = Decimal("-5.00")

        with self.assertRaises(ValidationError):
            self.activity.full_clean()

    def test_protect_module_with_activities(self):
        with self.assertRaises(ProtectedError):
            self.module.delete()

    def test_active_methodologies(self):
        Methodology.objects.create(
            code="INACTIVE",
            name="Metodología inactiva",
            active=False,
        )

        self.assertEqual(
            list(get_active_methodologies()),
            [self.methodology],
        )

    def test_methodology_phase_order(self):
        second_phase = MethodologyPhase.objects.create(
            methodology=self.methodology,
            code="EXPLORE",
            name="Exploración",
            sequence=2,
        )

        self.assertEqual(
            list(get_active_methodology_phases("ACTIVATE")),
            [self.phase, second_phase],
        )

    def test_duplicate_phase_order(self):
        duplicate = MethodologyPhase(
            methodology=self.methodology,
            code="EXPLORE",
            name="Exploración",
            sequence=1,
        )

        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_inactive_methodology_excludes_phases(self):
        self.methodology.active = False
        self.methodology.save()

        self.assertFalse(
            get_active_methodology_phases("ACTIVATE").exists()
        )