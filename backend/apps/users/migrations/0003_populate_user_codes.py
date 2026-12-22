from secrets import token_hex

from django.db import migrations


def populate_user_codes(apps, schema_editor):
    User = apps.get_model("users", "User")
    users = User.objects.using(schema_editor.connection.alias)

    for user in users.filter(code__isnull=True):
        code = f"USR-{token_hex(8).upper()}"

        while users.filter(code=code).exists():
            code = f"USR-{token_hex(8).upper()}"

        user.code = code
        user.save(update_fields=["code"])


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0002_user_code"),
    ]

    operations = [
        migrations.RunPython(
            populate_user_codes,
            migrations.RunPython.noop,
        ),
    ]