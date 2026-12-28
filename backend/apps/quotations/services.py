from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db.models import Q, Sum

from .models import Quotation, QuotationPhase


METHODOLOGY_PHASES = {
    Quotation.Methodology.ASAP: [
        "Fase 1: Preparación del proyecto",
        "Fase 2: Planes de negocio",
        "Fase 3: Realización",
        "Fase 4: Preparación final",
        "Fase 5: Go Live",
    ],
    Quotation.Methodology.ACTIVATE: [
        "Discover",
        "Prepare",
        "Explore",
        "Realize",
        "Deploy",
        "Run",
    ],
    Quotation.Methodology.AGILE: [
        "Planeación",
        "Diseño",
        "Desarrollo",
        "Pruebas",
        "Entrega",
    ],
    Quotation.Methodology.SCRUM: [
        "Product Backlog",
        "Sprint Planning",
        "Sprint",
        "Sprint Review",
        "Retrospectiva",
    ],
    Quotation.Methodology.ITIL: [
        "Estrategia",
        "Diseño",
        "Transición",
        "Operación",
        "Mejora continua",
    ],
}


def calculate_business_days(start_date, end_date):
    if not start_date or not end_date:
        return 0

    if start_date > end_date:
        return 0

    total_days = 0
    current_date = start_date

    while current_date <= end_date:
        if current_date.weekday() < 5:
            total_days += 1

        current_date += timedelta(days=1)

    return total_days


def get_quotations(
    search="",
    status="",
    client=None,
    methodology="",  # NB - Filtro de metodología
):
    quotations = (
        Quotation.objects
        .select_related(
            "client",
            "exchange_rate",
        )
        .prefetch_related(
            "resources",
            "phases",
        )
    )

    if search:
        quotations = quotations.filter(
            Q(name__icontains=search)
            | Q(client__name__icontains=search)
        )

    if status:
        quotations = quotations.filter(
            status=status
        )

    if client is not None:
        quotations = quotations.filter(
            client=client
        )

    # NB - Inicio: Filtro de metodología
    if methodology:
        quotations = quotations.filter(
            methodology=methodology
        )
    # NB - Fin: Filtro de metodología

    return quotations


def initialize_methodology_phases(quotation):
    if quotation.phases.exists():
        return quotation.phases.all()

    phase_names = METHODOLOGY_PHASES[
        quotation.methodology
    ]

    phase_count = len(phase_names)

    base_percentage = (
        Decimal("100.00")
        / Decimal(phase_count)
    ).quantize(Decimal("0.01"))

    phases = []

    for index, phase_name in enumerate(
        phase_names,
        start=1,
    ):
        if index == phase_count:
            previous_total = (
                base_percentage
                * Decimal(phase_count - 1)
            )

            percentage = (
                Decimal("100.00")
                - previous_total
            )
        else:
            percentage = base_percentage

        phases.append(
            QuotationPhase(
                quotation=quotation,
                order=index,
                name=phase_name,
                percentage=percentage,
                selected_days=[],
            )
        )

    QuotationPhase.objects.bulk_create(phases)

    return quotation.phases.all()


def recalculate_quotation(quotation):
    totals = quotation.resources.aggregate(
        estimated_usd=Sum("total_usd"),
        estimated_mxn=Sum("total_mxn"),
    )

    estimated_usd = (
        totals["estimated_usd"]
        or Decimal("0.00")
    )

    estimated_mxn = (
        totals["estimated_mxn"]
        or Decimal("0.00")
    )

    discount_value = max(
        quotation.discount_value,
        Decimal("0.00"),
    )

    if (
        quotation.discount_type
        == Quotation.DiscountType.PERCENTAGE
    ):
        percentage = min(
            discount_value,
            Decimal("100.00"),
        )

        discount_usd = (
            estimated_usd
            * percentage
            / Decimal("100")
        )

        discount_mxn = (
            estimated_mxn
            * percentage
            / Decimal("100")
        )
    else:
        discount_mxn = min(
            discount_value,
            estimated_mxn,
        )

        if quotation.exchange_rate_value > 0:
            discount_usd = (
                discount_mxn
                / quotation.exchange_rate_value
            )
        else:
            discount_usd = Decimal("0.00")

    quotation.business_days = (
        calculate_business_days(
            quotation.start_date,
            quotation.end_date,
        )
    )

    quotation.estimated_usd = (
        estimated_usd.quantize(
            Decimal("0.01")
        )
    )

    quotation.estimated_mxn = (
        estimated_mxn.quantize(
            Decimal("0.01")
        )
    )

    quotation.discount_usd = (
        discount_usd.quantize(
            Decimal("0.01")
        )
    )

    quotation.discount_mxn = (
        discount_mxn.quantize(
            Decimal("0.01")
        )
    )

    quotation.final_usd = (
        estimated_usd
        - discount_usd
    ).quantize(Decimal("0.01"))

    quotation.final_mxn = (
        estimated_mxn
        - discount_mxn
    ).quantize(Decimal("0.01"))

    quotation.save(
        update_fields=[
            "business_days",
            "estimated_usd",
            "estimated_mxn",
            "discount_usd",
            "discount_mxn",
            "final_usd",
            "final_mxn",
            "updated_at",
        ]
    )

    return quotation



# NB - Inicio: Validación de planeación de cotizaciones
def validate_quotation_plan(
    quotation,
    resources=None,
    phases=None,
):
    errors = {}

    if resources is None:
        resources = (
            list(quotation.resources.all())
            if quotation.pk
            else []
        )

    if phases is None:
        phases = (
            list(quotation.phases.all())
            if quotation.pk
            else []
        )

    business_days = calculate_business_days(
        quotation.start_date,
        quotation.end_date,
    )

    if not resources:
        errors["resources"] = (
            "Selecciona al menos un recurso."
        )

    if not phases:
        errors["phases"] = (
            "La cotización debe tener fases."
        )
    else:
        percentage_total = sum(
            (
                phase.percentage
                for phase in phases
            ),
            Decimal("0.00"),
        )

        if percentage_total != Decimal("100.00"):
            errors["percentages"] = (
                "El porcentaje total de las "
                "fases debe sumar 100%."
            )

        assigned_days = [
            day
            for phase in phases
            for day in phase.selected_days
        ]

        expected_days = set(
            range(1, business_days + 1)
        )

        if (
            any(
                type(day) is not int
                for day in assigned_days
            )
            or set(assigned_days) != expected_days
            or len(assigned_days) != business_days
        ):
            errors["planning_days"] = (
                "Cada día hábil debe estar "
                "asignado una sola vez entre "
                "las fases."
            )

    if errors:
        raise ValidationError(errors)

    return True
# NB - Fin: Validación de planeación de cotizaciones
