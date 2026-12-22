from django.contrib.auth import authenticate
from django.contrib.auth.models import Group, Permission
from django.test import TestCase

from .models import User


class UserTests(TestCase):

    def test_generate_user_code(self):
        user = User.objects.create_user(username="usuario_prueba")

        self.assertTrue(user.code.startswith("USR-"))
        self.assertEqual(len(user.code), 20)

    def test_unique_user_codes(self):
        user1 = User.objects.create_user(username="usuario1")
        user2 = User.objects.create_user(username="usuario2")

        self.assertNotEqual(user1.code, user2.code)

    def test_preserve_user_code(self):
        user = User.objects.create_user(username="usuario_prueba")
        original_code = user.code

        user.first_name = "Noel"
        user.save()
        user.refresh_from_db()

        self.assertEqual(user.code, original_code)

    def test_inactive_user(self):
        User.objects.create_user(
            username="usuario_inactivo",
            password="TestPassword123!",
            is_active=False,
        )

        user = authenticate(
            username="usuario_inactivo",
            password="TestPassword123!",
        )

        self.assertIsNone(user)

    def test_group_permissions(self):
        user = User.objects.create_user(username="consultor")

        group = Group.objects.create(name="Consulta")

        permission = Permission.objects.get(
            content_type__app_label="users",
            codename="view_user",
        )

        group.permissions.add(permission)
        user.groups.add(group)

        self.assertTrue(user.has_perm("users.view_user"))
        self.assertFalse(user.has_perm("users.change_user"))