from django.conf import settings
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class Activity(TimeStampedModel):
    class Status(models.TextChoices):
        NEW = "new", "Nueva"
        IN_PROGRESS = "in_progress", "En progreso"
        ON_HOLD = "on_hold", "En espera"
        COMPLETED = "completed", "Completada"
        CANCELLED = "cancelled", "Cancelada"

    class Priority(models.TextChoices):
        LOW = "low", "Baja"
        MEDIUM = "medium", "Media"
        HIGH = "high", "Alta"
        CRITICAL = "critical", "Crítica"

    code = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        verbose_name="Código",
    )

    title = models.CharField(
        max_length=200,
        verbose_name="Título",
    )

    description = models.TextField(
        blank=True,
        verbose_name="Descripción",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name="Estado",
    )

    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
        verbose_name="Prioridad",
    )

    progress = models.PositiveSmallIntegerField(
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
        verbose_name="Avance",
    )

    start_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Fecha de inicio",
    )

    due_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Fecha límite",
    )

    estimated_hours = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Horas estimadas",
    )

    registered_hours = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        verbose_name="Horas registradas",
    )

    responsible = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_activities",
        verbose_name="Responsable",
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_activities",
        verbose_name="Creada por",
    )

    class Meta:
        ordering = ["due_date", "-created_at"]
        verbose_name = "Actividad"
        verbose_name_plural = "Actividades"

    def __str__(self):
        return (
            f"{self.code or 'Sin código'} - "
            f"{self.title}"
        )

    def save(self, *args, **kwargs):
        creating = self.pk is None
        super().save(*args, **kwargs)

        if creating and not self.code:
            self.code = f"ACT-{self.pk:04d}"

            type(self).objects.filter(
                pk=self.pk
            ).update(
                code=self.code
            )


class ActivityProgress(TimeStampedModel):
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name="progress_records",
        verbose_name="Actividad",
    )

    progress = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
        verbose_name="Porcentaje de avance",
    )

    comment = models.TextField(
        blank=True,
        verbose_name="Descripción del avance",
    )

    registered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="activity_progress_records",
        verbose_name="Registrado por",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Registro de avance"
        verbose_name_plural = "Registros de avance"

    def __str__(self):
        return (
            f"{self.activity.code} - "
            f"{self.progress}%"
        )


class ActivityComment(TimeStampedModel):
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Actividad",
    )

    comment = models.TextField(
        verbose_name="Comentario",
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="activity_comments",
        verbose_name="Autor",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Comentario"
        verbose_name_plural = "Comentarios"

    def __str__(self):
        return (
            f"Comentario en "
            f"{self.activity.code}"
        )


class TimeEntry(TimeStampedModel):
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name="time_entries",
        verbose_name="Actividad",
    )

    work_date = models.DateField(
        default=timezone.localdate,
        verbose_name="Fecha de trabajo",
    )

    hours = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[
            MinValueValidator(0.01),
        ],
        verbose_name="Horas trabajadas",
    )

    description = models.TextField(
        blank=True,
        verbose_name="Descripción del trabajo",
    )

    registered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="time_entries",
        verbose_name="Registrado por",
    )

    class Meta:
        ordering = [
            "-work_date",
            "-created_at",
        ]
        verbose_name = "Registro de tiempo"
        verbose_name_plural = "Registros de tiempo"

    def __str__(self):
        return (
            f"{self.activity.code} - "
            f"{self.hours} horas"
        )


class ActivityStatusHistory(TimeStampedModel):
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name="status_history",
        verbose_name="Actividad",
    )

    previous_status = models.CharField(
        max_length=20,
        choices=Activity.Status.choices,
        blank=True,
        verbose_name="Estado anterior",
    )

    new_status = models.CharField(
        max_length=20,
        choices=Activity.Status.choices,
        verbose_name="Nuevo estado",
    )

    comment = models.TextField(
        blank=True,
        verbose_name="Comentario",
    )

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="activity_status_changes",
        verbose_name="Modificado por",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Historial de estado"
        verbose_name_plural = "Historial de estados"

    def __str__(self):
        return (
            f"{self.activity.code}: "
            f"{self.previous_status or 'Sin estado'} "
            f"→ {self.new_status}"
        )