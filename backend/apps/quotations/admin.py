from django.contrib import admin

# NB - Inicio: Importación de formularios
from django.core.exceptions import ValidationError

from .forms import (
    QuotationForm,
    get_formset_instances,
)
# NB - Fin: Importación de formularios

from .models import (
    Quotation,
    QuotationPhase,
    QuotationResource,
)
from .services import (
    initialize_methodology_phases,
    recalculate_quotation,
)


class QuotationResourceInline(admin.TabularInline):
    model = QuotationResource
    extra = 0

    fields = (
        "tariff",
        "resource_number",
        "selected_days",
        "concept",
        "days",
        "hours",
        "hourly_rate_usd",
        "hourly_rate_mxn",
        "total_usd",
        "total_mxn",
    )

    readonly_fields = (
        "concept",
        "days",
        "hours",
        "hourly_rate_usd",
        "hourly_rate_mxn",
        "total_usd",
        "total_mxn",
    )


class QuotationPhaseInline(admin.TabularInline):
    model = QuotationPhase
    extra = 0

    fields = (
        "order",
        "name",
        "percentage",
        "selected_days",
        "days",
    )

    readonly_fields = (
        "days",
    )


@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):

    # NB - Inicio: Formulario personalizado
    form = QuotationForm
    # NB - Fin: Formulario personalizado

    list_display = (
        "id",
        "name",
        "client",
        "status",
        "methodology",
        "business_days",
        "estimated_usd",
        "estimated_mxn",
        "final_usd",
        "final_mxn",
        "created_at",
    )

    list_filter = (
        "status",
        "methodology",
        "client",
        "start_date",
    )

    search_fields = (
        "name",
        "client__name",
        "comment",
    )

    list_select_related = (
        "client",
        "exchange_rate",
    )

    readonly_fields = (
        "exchange_rate_value",
        "business_days",
        "estimated_usd",
        "estimated_mxn",
        "discount_usd",
        "discount_mxn",
        "final_usd",
        "final_mxn",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Información general",
            {
                "fields": (
                    "name",
                    "client",
                    "start_date",
                    "end_date",
                    "status",
                )
            },
        ),
        (
            "Tipo de cambio y descuento",
            {
                "fields": (
                    "exchange_rate",
                    "exchange_rate_value",
                    "discount_type",
                    "discount_value",
                )
            },
        ),
        (
            "Planeación",
            {
                "fields": (
                    "methodology",
                    "business_days",
                    "comment",
                )
            },
        ),
        (
            "Resumen financiero",
            {
                "fields": (
                    "estimated_usd",
                    "estimated_mxn",
                    "discount_usd",
                    "discount_mxn",
                    "final_usd",
                    "final_mxn",
                )
            },
        ),
        (
            "Auditoría",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": (
                    "collapse",
                ),
            },
        ),
    )

    inlines = (
        QuotationResourceInline,
        QuotationPhaseInline,
    )

    # NB - Inicio: Asociar petición al formulario
    def get_form(self, request, obj=None, **kwargs):
        form_class = super().get_form(
            request,
            obj,
            **kwargs,
        )

        class RequestQuotationForm(form_class):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.planning_request = request

            # NB - Inicio: Validación conjunta de planeación
            def _post_clean(self):
                super()._post_clean()

                if self.errors:
                    return

                formsets = getattr(
                    self.planning_request,
                    "planning_formsets",
                    None,
                )

                if formsets is None:
                    return

                if not all(
                    [formset.is_valid() for formset in formsets]
                ):
                    return

                resources, phases = (
                    self_admin.get_planning_instances(formsets)
                )

                try:
                    self.validate_plan(resources, phases)
                except ValidationError as error:
                    self.add_error(None, error.messages)
            # NB - Fin: Validación conjunta de planeación

        self_admin = self

        return RequestQuotationForm
    # NB - Fin: Asociar petición al formulario

    # NB - Inicio: Asociar formularios relacionados
    def _create_formsets(self, request, obj, change):
        formsets, inline_instances = super()._create_formsets(
            request,
            obj,
            change,
        )

        request.planning_formsets = formsets

        return formsets, inline_instances
    # NB - Fin: Asociar formularios relacionados

    # NB - Inicio: Obtener datos de planeación
    def get_planning_instances(self, formsets):
        resources = []
        phases = []

        for formset in formsets:
            if formset.model == QuotationResource:
                resources = get_formset_instances(formset)

            elif formset.model == QuotationPhase:
                phases = get_formset_instances(formset)

        return resources, phases
    # NB - Fin: Obtener datos de planeación

    def save_model(
        self,
        request,
        obj,
        form,
        change,
    ):
        super().save_model(
            request,
            obj,
            form,
            change,
        )

        initialize_methodology_phases(obj)

    def save_related(
        self,
        request,
        form,
        formsets,
        change,
    ):
        super().save_related(
            request,
            form,
            formsets,
            change,
        )

        recalculate_quotation(
            form.instance
        )


@admin.register(QuotationResource)
class QuotationResourceAdmin(
    admin.ModelAdmin
):
    list_display = (
        "quotation",
        "concept",
        "resource_number",
        "days",
        "hours",
        "hourly_rate_usd",
        "hourly_rate_mxn",
        "total_usd",
        "total_mxn",
    )

    list_filter = (
        "concept_type",
        "quotation__client",
    )

    search_fields = (
        "quotation__name",
        "quotation__client__name",
        "concept",
    )

    list_select_related = (
        "quotation",
        "tariff",
    )

    readonly_fields = (
        "concept_type",
        "concept",
        "days",
        "hours",
        "hourly_rate_usd",
        "hourly_rate_mxn",
        "total_usd",
        "total_mxn",
        "created_at",
        "updated_at",
    )

    def save_model(
        self,
        request,
        obj,
        form,
        change,
    ):
        super().save_model(
            request,
            obj,
            form,
            change,
        )

        recalculate_quotation(
            obj.quotation
        )

    def delete_model(
        self,
        request,
        obj,
    ):
        quotation = obj.quotation

        super().delete_model(
            request,
            obj,
        )

        recalculate_quotation(
            quotation
        )


@admin.register(QuotationPhase)
class QuotationPhaseAdmin(admin.ModelAdmin):
    list_display = (
        "quotation",
        "order",
        "name",
        "percentage",
        "days",
        "estimated_mxn_display",
        "final_mxn_display",
    )

    list_filter = (
        "quotation__methodology",
        "quotation__client",
    )

    search_fields = (
        "quotation__name",
        "name",
    )

    list_select_related = (
        "quotation",
    )

    readonly_fields = (
        "days",
        "estimated_mxn_display",
        "estimated_usd_display",
        "final_mxn_display",
        "final_usd_display",
        "created_at",
        "updated_at",
    )

    @admin.display(
        description="Estimado MXN"
    )
    def estimated_mxn_display(
        self,
        phase,
    ):
        return phase.estimated_mxn

    @admin.display(
        description="Estimado USD"
    )
    def estimated_usd_display(
        self,
        phase,
    ):
        return phase.estimated_usd

    @admin.display(
        description="Final MXN"
    )
    def final_mxn_display(
        self,
        phase,
    ):
        return phase.final_mxn

    @admin.display(
        description="Final USD"
    )
    def final_usd_display(
        self,
        phase,
    ):
        return phase.final_usd