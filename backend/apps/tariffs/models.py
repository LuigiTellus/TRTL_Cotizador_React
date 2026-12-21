from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from apps.clients.models import Client
from apps.core.models import TimeStampedModel


class ExchangeRate(TimeStampedModel):
    source_currency = models.CharField(
        max_length=3,
        default="USD",
        verbose_name="Moneda de origen",
    )

    target_currency = models.CharField(
        max_length=3,
        default="MXN",
        verbose_name="Moneda de destino",
    )

    rate = models.DecimalField(
        max_digits=12,
        decimal_places=6,
        validators=[
            MinValueValidator(Decimal("0.000001")),
        ],
        verbose_name="Tipo de cambio",
    )

    effective_date = models.DateField(
        default=timezone.localdate,
        verbose_name="Fecha de vigencia",
    )

    active = models.BooleanField(
        default=True,
        verbose_name="Activo",
    )

    class Meta:
        ordering = ["-effective_date"]
        verbose_name = "Tipo de cambio"
        verbose_name_plural = "Tipos de cambio"
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "source_currency",
                    "target_currency",
                    "effective_date",
                ],
                name="unique_exchange_rate_per_date",
            ),
        ]

    def __str__(self):
        return (
            f"{self.source_currency}/"
            f"{self.target_currency} - {self.rate}"
        )


class Tariff(TimeStampedModel):
    class ConceptType(models.TextChoices):
        MODULE = "module", "Módulo"
        RESOURCE = "resource", "Recurso"
        SERVICE = "service", "Servicio"

    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="tariffs",
        verbose_name="Cliente",
    )

    concept_type = models.CharField(
        max_length=20,
        choices=ConceptType.choices,
        default=ConceptType.MODULE,
        verbose_name="Tipo de concepto",
    )

    concept = models.CharField(
        max_length=100,
        verbose_name="Módulo, recurso o servicio",
    )

    hourly_rate_usd = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01")),
        ],
        verbose_name="Tarifa USD por hora",
    )

    exchange_rate = models.ForeignKey(
        ExchangeRate,
        on_delete=models.PROTECT,
        related_name="tariffs",
        verbose_name="Tipo de cambio",
    )

    active = models.BooleanField(
        default=True,
        verbose_name="Activo",
    )

    class Meta:
        ordering = ["client__name", "concept"]
        verbose_name = "Tarifa"
        verbose_name_plural = "Tarifas"
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "client",
                    "concept_type",
                    "concept",
                ],
                name="unique_tariff_per_client_concept",
            ),
        ]

    @property
    def hourly_rate_mxn(self):
        return (
            self.hourly_rate_usd
            * self.exchange_rate.rate
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return (
            f"{self.client} - {self.concept}: "
            f"${self.hourly_rate_usd} USD/h"
        )