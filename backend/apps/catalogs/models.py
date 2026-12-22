from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.core.models import TimeStampedModel


class SapModule(TimeStampedModel):
    code = models.CharField(max_length=20, unique=True, verbose_name="Código")
    name = models.CharField(max_length=100, verbose_name="Nombre")
    description = models.TextField(blank=True, verbose_name="Descripción")
    active = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        ordering = ["code"]
        verbose_name = "Módulo SAP"
        verbose_name_plural = "Módulos SAP"

    def __str__(self):
        return f"{self.code} - {self.name}"


class FunctionalActivity(TimeStampedModel):
    module = models.ForeignKey(
        SapModule,
        on_delete=models.PROTECT,
        related_name="functional_activities",
        verbose_name="Módulo SAP",
    )

    code = models.CharField(max_length=30, unique=True, verbose_name="Código")
    name = models.CharField(max_length=150, verbose_name="Nombre")
    description = models.TextField(blank=True, verbose_name="Descripción")

    suggested_hours = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.00"))],
        verbose_name="Horas sugeridas",
    )

    active = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        ordering = ["module__code", "code"]
        verbose_name = "Actividad funcional"
        verbose_name_plural = "Actividades funcionales"

    def __str__(self):
        return f"{self.code} - {self.name}"


class Methodology(TimeStampedModel):
    code = models.CharField(max_length=20, unique=True, verbose_name="Código")
    name = models.CharField(max_length=100, verbose_name="Nombre")
    description = models.TextField(blank=True, verbose_name="Descripción")
    active = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        ordering = ["code"]
        verbose_name = "Metodología"
        verbose_name_plural = "Metodologías"

    def __str__(self):
        return f"{self.code} - {self.name}"


class MethodologyPhase(TimeStampedModel):
    methodology = models.ForeignKey(
        Methodology,
        on_delete=models.PROTECT,
        related_name="phases",
        verbose_name="Metodología",
    )

    code = models.CharField(max_length=20, verbose_name="Código")
    name = models.CharField(max_length=100, verbose_name="Nombre")
    description = models.TextField(blank=True, verbose_name="Descripción")

    sequence = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Orden",
    )

    active = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        ordering = ["methodology__code", "sequence"]
        verbose_name = "Fase de metodología"
        verbose_name_plural = "Fases de metodologías"

        constraints = [
            models.UniqueConstraint(
                fields=["methodology", "code"],
                name="unique_phase_code_per_methodology",
            ),
            models.UniqueConstraint(
                fields=["methodology", "sequence"],
                name="unique_phase_order_per_methodology",
            ),
        ]

    def __str__(self):
        return f"{self.methodology.code} - {self.name}"