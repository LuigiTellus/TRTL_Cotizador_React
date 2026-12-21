from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models

from apps.core.models import TimeStampedModel


class Area(TimeStampedModel):
    code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Código",
    )

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nombre",
    )

    description = models.TextField(
        blank=True,
        verbose_name="Descripción",
    )

    active = models.BooleanField(
        default=True,
        verbose_name="Activo",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Área"
        verbose_name_plural = "Áreas"

    def __str__(self):
        return f"{self.code} - {self.name}"


class Position(TimeStampedModel):
    name = models.CharField(
        max_length=100,
        verbose_name="Nombre",
    )

    area = models.ForeignKey(
        Area,
        on_delete=models.PROTECT,
        related_name="positions",
        verbose_name="Área",
    )

    description = models.TextField(
        blank=True,
        verbose_name="Descripción",
    )

    active = models.BooleanField(
        default=True,
        verbose_name="Activo",
    )

    class Meta:
        ordering = ["area__name", "name"]
        verbose_name = "Puesto"
        verbose_name_plural = "Puestos"
        constraints = [
            models.UniqueConstraint(
                fields=["area", "name"],
                name="unique_position_per_area",
            ),
        ]

    def __str__(self):
        return f"{self.name} - {self.area.name}"


class TeamMember(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="team_profile",
        verbose_name="Usuario",
    )

    position = models.ForeignKey(
        Position,
        on_delete=models.PROTECT,
        related_name="members",
        verbose_name="Puesto",
    )

    manager = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="direct_reports",
        verbose_name="Jefe directo",
    )

    available = models.BooleanField(
        default=True,
        verbose_name="Disponible",
    )

    weekly_capacity_hours = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=Decimal("40.00"),
        validators=[
            MinValueValidator(Decimal("0.00")),
            MaxValueValidator(Decimal("168.00")),
        ],
        verbose_name="Capacidad semanal en horas",
    )

    notes = models.TextField(
        blank=True,
        verbose_name="Notas",
    )

    active = models.BooleanField(
        default=True,
        verbose_name="Activo",
    )

    class Meta:
        ordering = [
            "position__area__name",
            "user__first_name",
            "user__username",
        ]
        verbose_name = "Integrante del equipo"
        verbose_name_plural = "Integrantes del equipo"

    def clean(self):
        super().clean()

        if self.manager_id and self.manager_id == self.pk:
            raise ValidationError(
                {
                    "manager": (
                        "Un integrante no puede ser su propio jefe."
                    )
                }
            )

    def __str__(self):
        return str(self.user)