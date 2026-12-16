from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.activities.models import Activity

from .services import (
    get_member_workload,
    get_team_members,
)


User = get_user_model()


class TeamServicesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="integrante",
            first_name="Usuario",
            last_name="Prueba",
            password="Prueba12345",
        )

        Activity.objects.create(
            title="Actividad atrasada",
            status=Activity.Status.IN_PROGRESS,
            progress=50,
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
            progress=100,
            responsible=self.user,
            created_by=self.user,
        )

    def test_get_team_members(self):
        member = get_team_members().get(
            pk=self.user.pk
        )

        self.assertEqual(
            member.total_activities,
            2,
        )

        self.assertEqual(
            member.active_activities,
            1,
        )

        self.assertEqual(
            member.overdue_activities,
            1,
        )

    def test_get_member_workload(self):
        workload = get_member_workload(
            self.user
        )

        self.assertEqual(
            workload["total"],
            2,
        )

        self.assertEqual(
            workload["in_progress"],
            1,
        )

        self.assertEqual(
            workload["completed"],
            1,
        )

        self.assertEqual(
            workload["overdue"],
            1,
        )