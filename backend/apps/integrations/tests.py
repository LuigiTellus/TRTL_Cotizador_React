from django.apps import apps
from django.test import SimpleTestCase


class IntegrationsConfigTests(SimpleTestCase):
    def test_integrations_app_is_configured(self):
        config = apps.get_app_config("integrations")

        self.assertEqual(
            config.name,
            "apps.integrations",
        )