from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import (
    Activity,
    ActivityComment,
    ActivityProgress,
    ActivityStatusHistory,
    TimeEntry,
)
from .services import (
    change_status,
    register_comment,
    register_progress,
    register_time,
)


User = get_user_model()


class ActivityServicesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="usuario_prueba",
            password="Prueba12345",
        )

        self.activity = Activity.objects.create(
            title="Actividad de prueba",
            description=(
                "Actividad para probar el backend"
            ),
            responsible=self.user,
            created_by=self.user,
        )

    def test_activity_generates_code(self):
        self.assertIsNotNone(
            self.activity.code
        )

        self.assertTrue(
            self.activity.code.startswith(
                "ACT-"
            )
        )

    def test_register_progress(self):
        register_progress(
            activity=self.activity,
            progress=50,
            registered_by=self.user,
            comment="Se completó la mitad.",
        )

        self.activity.refresh_from_db()

        self.assertEqual(
            self.activity.progress,
            50,
        )

        self.assertEqual(
            self.activity.status,
            Activity.Status.IN_PROGRESS,
        )

        self.assertEqual(
            ActivityProgress.objects.count(),
            1,
        )

    def test_complete_activity_with_progress(self):
        register_progress(
            activity=self.activity,
            progress=100,
            registered_by=self.user,
            comment="Actividad terminada.",
        )

        self.activity.refresh_from_db()

        self.assertEqual(
            self.activity.progress,
            100,
        )

        self.assertEqual(
            self.activity.status,
            Activity.Status.COMPLETED,
        )

    def test_register_comment(self):
        register_comment(
            activity=self.activity,
            author=self.user,
            comment="Comentario de prueba.",
        )

        self.assertEqual(
            ActivityComment.objects.count(),
            1,
        )

    def test_register_time(self):
        register_time(
            activity=self.activity,
            hours=Decimal("2.50"),
            registered_by=self.user,
            description="Trabajo realizado.",
        )

        register_time(
            activity=self.activity,
            hours=Decimal("1.50"),
            registered_by=self.user,
            description="Trabajo adicional.",
        )

        self.activity.refresh_from_db()

        self.assertEqual(
            TimeEntry.objects.count(),
            2,
        )

        self.assertEqual(
            self.activity.registered_hours,
            Decimal("4.00"),
        )

    def test_change_status(self):
        history = change_status(
            activity=self.activity,
            new_status=(
                Activity.Status.IN_PROGRESS
            ),
            changed_by=self.user,
            comment="Se inició la actividad.",
        )

        self.activity.refresh_from_db()

        self.assertEqual(
            self.activity.status,
            Activity.Status.IN_PROGRESS,
        )

        self.assertEqual(
            ActivityStatusHistory.objects.count(),
            1,
        )

        self.assertEqual(
            history.previous_status,
            Activity.Status.NEW,
        )

        self.assertEqual(
            history.new_status,
            Activity.Status.IN_PROGRESS,
        )

    def test_completed_status_sets_progress(self):
        change_status(
            activity=self.activity,
            new_status=(
                Activity.Status.COMPLETED
            ),
            changed_by=self.user,
            comment="Trabajo terminado.",
        )

        self.activity.refresh_from_db()

        self.assertEqual(
            self.activity.status,
            Activity.Status.COMPLETED,
        )

        self.assertEqual(
            self.activity.progress,
            100,
        )

    def test_repeated_status_is_not_registered(self):
        result = change_status(
            activity=self.activity,
            new_status=Activity.Status.NEW,
            changed_by=self.user,
        )

        self.assertIsNone(result)

        self.assertEqual(
            ActivityStatusHistory.objects.count(),
            0,
        )