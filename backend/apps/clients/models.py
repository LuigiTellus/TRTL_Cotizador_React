from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class Client(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Activo"
        INACTIVE = "inactive", "Inactivo"

    name = models.CharField(
        max_length=200,
        unique=True,
        verbose_name="Nombre",
    )

    comment = models.TextField(
        blank=True,
        verbose_name="Comentario",
    )

    entry_date = models.DateField(
        default=timezone.localdate,
        verbose_name="Fecha de ingreso",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        verbose_name="Estado",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return self.name