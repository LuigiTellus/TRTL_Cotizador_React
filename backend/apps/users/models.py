from secrets import token_hex

from django.contrib.auth.models import AbstractUser
from django.db import models


def generate_user_code():
    return f"USR-{token_hex(8).upper()}"


class User(AbstractUser):

    code = models.CharField(
        max_length=20,
        unique=True,
        default=generate_user_code,
        editable=False,
        verbose_name="Código de usuario",
    )

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def __str__(self):
        return self.get_full_name() or self.username