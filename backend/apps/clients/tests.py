from datetime import date

from django.test import TestCase

from .models import Client
from .services import get_clients


class ClientTests(TestCase):
    def setUp(self):
        self.active_client = Client.objects.create(
            name="Vitafoods",
            comment="Cliente Vitafoods",
            entry_date=date(2026, 1, 15),
        )

        self.inactive_client = Client.objects.create(
            name="Cotemar",
            comment="Cliente Cotemar",
            entry_date=date(2026, 4, 20),
            status=Client.Status.INACTIVE,
        )

    def test_client_defaults_and_string(self):
        self.assertEqual(
            self.active_client.status,
            Client.Status.ACTIVE,
        )

        self.assertEqual(
            str(self.active_client),
            "Vitafoods",
        )

    def test_filter_clients(self):
        results = get_clients(
            search="Vita",
            status=Client.Status.ACTIVE,
        )

        self.assertEqual(
            list(results),
            [self.active_client],
        )

    def test_order_clients_by_recent_date(self):
        results = list(
            get_clients(date_order="recent")
        )

        self.assertEqual(
            results[0],
            self.inactive_client,
        )