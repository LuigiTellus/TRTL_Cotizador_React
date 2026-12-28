from django import forms

from .models import Quotation

from .services import validate_quotation_plan

# NB - Inicio: Formulario de cotizaciones
class QuotationForm(forms.ModelForm):

    # NB - Inicio: Formularios relacionados
    planning_formsets = None
    # NB - Fin: Formularios relacionados

    class Meta:
        model = Quotation
        fields = "__all__"

    def validate_plan(self, resources, phases):

        # NB - Inicio: Validación según estado
        if self.instance.status not in (
            Quotation.Status.SENT,
            Quotation.Status.APPROVED,
        ):
            return
        # NB - Fin: Validación según estado

        validate_quotation_plan(
            quotation=self.instance,
            resources=resources,
            phases=phases,
        )    
# NB - Fin: Formulario de cotizaciones
# NB - Inicio: Obtener registros de formularios relacionados
def get_formset_instances(formset):
    instances = []

    for form in formset.forms:
        if not form.cleaned_data:
            continue

        if form.cleaned_data.get("DELETE", False):
            continue

        instances.append(form.instance)

    return instances
# NB - Fin: Obtener registros de formularios relacionados