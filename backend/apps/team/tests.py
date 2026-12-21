from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.activities.models import Activity

from .models import Area, Position, TeamMember
from .services import get_team_member_capacity


User = get_user_model()


class TeamModelsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="integrante_prueba",
            password="Prueba12345",
        )

        self.area = Area.objects.create(
            code="DEV",
            name="Desarrollo",
        )

        self.position = Position.objects.create(
            name="Desarrollador",
            area=self.area,
        )

    def test_create_area_and_position(self):
        self.assertEqual(
            str(self.area),
            "DEV - Desarrollo",
        )

        self.assertEqual(
            str(self.position),
            "Desarrollador - Desarrollo",
        )

    def test_create_team_member(self):
        member = TeamMember.objects.create(
            user=self.user,
            position=self.position,
        )

        self.assertTrue(member.available)
        self.assertTrue(member.active)

        self.assertEqual(
            member.weekly_capacity_hours,
            Decimal("40.00"),
        )

    def test_member_cannot_be_own_manager(self):
        member = TeamMember.objects.create(
            user=self.user,
            position=self.position,
        )

        member.manager = member

        with self.assertRaises(ValidationError):
            member.full_clean()

    def test_weekly_capacity_limit(self):
        member = TeamMember(
            user=self.user,
            position=self.position,
            weekly_capacity_hours=Decimal("169.00"),
        )

        with self.assertRaises(ValidationError):
            member.full_clean()

    def test_team_member_capacity(self):
        member = TeamMember.objects.create(
            user=self.user,
            position=self.position,
        )

        Activity.objects.create(
            title="Actividad asignada",
            responsible=self.user,
            estimated_hours=Decimal("20.00"),
            registered_hours=Decimal("5.00"),
        )

        workload = get_team_member_capacity(member)

        self.assertEqual(
            workload["activity_count"],
            1,
        )

        self.assertEqual(
            workload["utilization"],
            Decimal("50.00"),
        )

        self.assertTrue(workload["available"])
        