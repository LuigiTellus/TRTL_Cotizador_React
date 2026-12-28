from rest_framework import viewsets
from rest_framework.permissions import DjangoModelPermissions

# NB - Inicio: Validación de filtros REST
from rest_framework.exceptions import ValidationError
# NB - Fin: Validación de filtros REST

from .models import Quotation
from .serializers import QuotationSerializer
from .services import get_quotations


# NB - Inicio: Permisos de consulta de cotizaciones
class QuotationReadPermissions(DjangoModelPermissions):

    perms_map = {
        **DjangoModelPermissions.perms_map,
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
    }
# NB - Fin: Permisos de consulta de cotizaciones


# NB - Inicio: Vista REST de cotizaciones
class QuotationViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = Quotation.objects.all()
    serializer_class = QuotationSerializer
    permission_classes = [QuotationReadPermissions]

    # NB - Inicio: Filtros de consulta REST
    def get_queryset(self):
        if self.action != "list":
            return get_quotations()

        params = self.request.query_params

        search = params.get("search", "").strip()
        status = params.get("status", "").strip()
        client = params.get("client", "").strip()
        methodology = params.get("methodology", "").strip()

        if status and status not in Quotation.Status.values:
            raise ValidationError({
                "status": "Estado no válido."
            })

        if methodology and methodology not in Quotation.Methodology.values:
            raise ValidationError({
                "methodology": "Metodología no válida."
            })

        if client:
            try:
                client = int(client)

                if client <= 0 or client > 9223372036854775807:
                    raise ValueError

            except ValueError:
                raise ValidationError({
                    "client": "El cliente debe ser un ID válido."
                })
        else:
            client = None

        return get_quotations(
            search=search,
            status=status,
            client=client,
            methodology=methodology,
        )
    # NB - Fin: Filtros de consulta REST
# NB - Fin: Vista REST de cotizaciones