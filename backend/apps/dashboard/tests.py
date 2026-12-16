from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.activities.models import Activity

from .services import (
    get_activities_by_priority,
    get_activities_by_status,
    get_dashboard_summary,
    get_recent_activities,
)


User = get_user_model()


class DashboardServicesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="dashboard",
            password="Prueba12345",
        )

        Activity.objects.create(
            title="Actividad en progreso",
            status=Activity.Status.IN_PROGRESS,
            priority=Activity.Priority.HIGH,
            progress=50,
            registered_hours=Decimal("2.00"),
            due_date=(
                timezone.localdate()
                - timedelta(days=1)
            ),
            responsible=self.user,
            created_by=self.user,
        )

        Activity.objects.create(
            title="Actividad completada",
            status=Activity.Status.COMPLETED,
            priority=Activity.Priority.MEDIUM,
            progress=100,
            registered_hours=Decimal("3.00"),
            responsible=self.user,
            created_by=self.user,
        )

    def test_dashboard_summary(self):
        summary = get_dashboard_summary()

        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["in_progress"], 1)
        self.assertEqual(summary["completed"], 1)
        self.assertEqual(summary["overdue"], 1)

        self.assertEqual(
            summary["average_progress"],
            75,
        )

        self.assertEqual(
            summary["total_registered_hours"],
            Decimal("5.00"),
        )

    def test_activities_by_status(self):
        results = get_activities_by_status()

        status_totals = {
            item["status"]: item["total"]
            for item in results
        }

        self.assertEqual(
            status_totals[
                Activity.Status.IN_PROGRESS
            ],
            1,
        )

        self.assertEqual(
            status_totals[
                Activity.Status.COMPLETED
            ],
            1,
        )

    def test_activities_by_priority(self):
        results = get_activities_by_priority()

        priority_totals = {
            item["priority"]: item["total"]
            for item in results
        }

        self.assertEqual(
            priority_totals[
                Activity.Priority.HIGH
            ],
            1,
        )

        self.assertEqual(
            priority_totals[
                Activity.Priority.MEDIUM
            ],
            1,
        )

    def test_recent_activities(self):
        recent_activities = list(
            get_recent_activities(limit=1)
        )

        self.assertEqual(
            len(recent_activities),
            1,
        )