from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models

from apps.clients.models import Client
from apps.core.models import TimeStampedModel
from apps.tariffs.models import ExchangeRate, Tariff


class Quotation(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Borrador"
        SENT = "sent", "Enviada"
        APPROVED = "approved", "Aprobada"
        REJECTED = "rejected", "Rechazada"

    class DiscountType(models.TextChoices):
        PERCENTAGE = "percentage", "Porcentaje"
        FIXED = "fixed", "Monto fijo en MXN"

    class Methodology(models.TextChoices):
        ASAP = "asap", "Metodología ASAP"
        ACTIVATE = "activate", "SAP Activate"
        AGILE = "agile", "Agile"
        SCRUM = "scrum", "Scrum"
        ITIL = "itil", "ITIL"

    name = models.CharField(
        max_length=200,
        verbose_name="Nombre",
    )

    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="quotations",
        verbose_name="Cliente",
    )

    start_date = models.DateField(
        verbose_name="Fecha de inicio",
    )

    end_date = models.DateField(
        verbose_name="Fecha de fin",
    )

    business_days = models.PositiveIntegerField(
        default=0,
        verbose_name="Días hábiles",
    )

    exchange_rate = models.ForeignKey(
        ExchangeRate,
        on_delete=models.PROTECT,
        related_name="quotations",
        verbose_name="Tipo de cambio",
    )

    exchange_rate_value = models.DecimalField(
        max_digits=12,
        decimal_places=6,
        validators=[
            MinValueValidator(Decimal("0.000001")),
        ],
        verbose_name="Valor del tipo de cambio",
    )

    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices,
        default=DiscountType.PERCENTAGE,
        verbose_name="Tipo de descuento",
    )

    discount_value = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[
            MinValueValidator(Decimal("0.00")),
        ],
        verbose_name="Valor del descuento",
    )

    methodology = models.CharField(
        max_length=20,
        choices=Methodology.choices,
        default=Methodology.ASAP,
        verbose_name="Metodología",
    )

    comment = models.TextField(
        blank=True,
        verbose_name="Comentario",
    )

    estimated_usd = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Total estimado USD",
    )

    estimated_mxn = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Total estimado MXN",
    )

    discount_usd = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Descuento USD",
    )

    discount_mxn = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Descuento MXN",
    )

    final_usd = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Total final USD",
    )

    final_mxn = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Total final MXN",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        verbose_name="Estado",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Cotización"
        verbose_name_plural = "Cotizaciones"

    def clean(self):
        super().clean()

        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValidationError(
                    {
                        "end_date": (
                            "La fecha final no puede ser "
                            "anterior a la fecha inicial."
                        )
                    }
                )

        if (
            self.discount_type
            == self.DiscountType.PERCENTAGE
            and self.discount_value > Decimal("100.00")
        ):
            raise ValidationError(
                {
                    "discount_value": (
                        "El descuento porcentual no puede "
                        "ser mayor a 100."
                    )
                }
            )

    def save(self, *args, **kwargs):
        if (
            self.exchange_rate_id
            and not self.exchange_rate_value
        ):
            self.exchange_rate_value = (
                self.exchange_rate.rate
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.client}"


class QuotationResource(TimeStampedModel):
    quotation = models.ForeignKey(
        Quotation,
        on_delete=models.CASCADE,
        related_name="resources",
        verbose_name="Cotización",
    )

    tariff = models.ForeignKey(
        Tariff,
        on_delete=models.PROTECT,
        related_name="quotation_resources",
        verbose_name="Tarifa",
    )

    concept_type = models.CharField(
        max_length=20,
        choices=Tariff.ConceptType.choices,
        verbose_name="Tipo de concepto",
    )

    concept = models.CharField(
        max_length=100,
        verbose_name="Módulo, recurso o servicio",
    )

    resource_number = models.PositiveIntegerField(
        default=1,
        verbose_name="Número de recurso",
    )

    selected_days = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Días seleccionados",
    )

    days = models.PositiveIntegerField(
        default=0,
        verbose_name="Días",
    )

    hours = models.PositiveIntegerField(
        default=0,
        verbose_name="Horas",
    )

    hourly_rate_usd = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Tarifa USD por hora",
    )

    hourly_rate_mxn = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        verbose_name="Tarifa MXN por hora",
    )

    total_usd = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Total USD",
    )

    total_mxn = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Total MXN",
    )

    class Meta:
        ordering = [
            "quotation",
            "concept",
            "resource_number",
        ]
        verbose_name = "Recurso de cotización"
        verbose_name_plural = "Recursos de cotización"
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "quotation",
                    "tariff",
                    "resource_number",
                ],
                name=(
                    "unique_resource_number_per_"
                    "quotation_tariff"
                ),
            ),
        ]

    def clean(self):
        super().clean()

        if (
            self.quotation_id
            and self.tariff_id
            and self.tariff.client_id
            != self.quotation.client_id
        ):
            raise ValidationError(
                {
                    "tariff": (
                        "La tarifa debe pertenecer al "
                        "cliente de la cotización."
                    )
                }
            )

        if not isinstance(self.selected_days, list):
            raise ValidationError(
                {
                    "selected_days": (
                        "Los días seleccionados deben "
                        "guardarse como una lista."
                    )
                }
            )

    def save(self, *args, **kwargs):
        if self.tariff_id:
            self.concept_type = (
                self.tariff.concept_type
            )
            self.concept = self.tariff.concept
            self.hourly_rate_usd = (
                self.tariff.hourly_rate_usd
            )

        selected_days = {
            int(day)
            for day in self.selected_days
            if int(day) > 0
        }

        self.selected_days = sorted(selected_days)
        self.days = len(self.selected_days)
        self.hours = self.days * 8

        exchange_rate = (
            self.quotation.exchange_rate_value
        )

        self.hourly_rate_mxn = (
            self.hourly_rate_usd
            * exchange_rate
        ).quantize(Decimal("0.01"))

        self.total_usd = (
            self.hourly_rate_usd
            * self.hours
        ).quantize(Decimal("0.01"))

        self.total_mxn = (
            self.total_usd
            * exchange_rate
        ).quantize(Decimal("0.01"))

        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.quotation.name} - "
            f"{self.concept} #{self.resource_number}"
        )


class QuotationPhase(TimeStampedModel):
    quotation = models.ForeignKey(
        Quotation,
        on_delete=models.CASCADE,
        related_name="phases",
        verbose_name="Cotización",
    )

    order = models.PositiveIntegerField(
        verbose_name="Orden",
    )

    name = models.CharField(
        max_length=150,
        verbose_name="Nombre de la fase",
    )

    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00")),
            MaxValueValidator(Decimal("100.00")),
        ],
        verbose_name="Porcentaje",
    )

    selected_days = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Días seleccionados",
    )

    days = models.PositiveIntegerField(
        default=0,
        verbose_name="Días",
    )

    class Meta:
        ordering = ["quotation", "order"]
        verbose_name = "Fase de cotización"
        verbose_name_plural = "Fases de cotización"
        constraints = [
            models.UniqueConstraint(
                fields=["quotation", "order"],
                name="unique_phase_order_per_quotation",
            ),
        ]

    def clean(self):
        super().clean()

        if not isinstance(self.selected_days, list):
            raise ValidationError(
                {
                    "selected_days": (
                        "Los días seleccionados deben "
                        "guardarse como una lista."
                    )
                }
            )

    def save(self, *args, **kwargs):
        selected_days = {
            int(day)
            for day in self.selected_days
            if int(day) > 0
        }

        self.selected_days = sorted(selected_days)
        self.days = len(self.selected_days)

        super().save(*args, **kwargs)

    @property
    def estimated_mxn(self):
        return (
            self.quotation.estimated_mxn
            * self.percentage
            / Decimal("100")
        ).quantize(Decimal("0.01"))

    @property
    def estimated_usd(self):
        return (
            self.quotation.estimated_usd
            * self.percentage
            / Decimal("100")
        ).quantize(Decimal("0.01"))

    @property
    def final_mxn(self):
        return (
            self.quotation.final_mxn
            * self.percentage
            / Decimal("100")
        ).quantize(Decimal("0.01"))

    @property
    def final_usd(self):
        return (
            self.quotation.final_usd
            * self.percentage
            / Decimal("100")
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return (
            f"{self.quotation.name} - "
            f"{self.order}. {self.name}"
        )