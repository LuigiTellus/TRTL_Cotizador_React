from rest_framework.routers import DefaultRouter

from .views import QuotationViewSet


# NB - Inicio: Rutas REST de cotizaciones
router = DefaultRouter()

router.register(
    r"quotations",
    QuotationViewSet,
    basename="quotation",
)

urlpatterns = router.urls
# NB - Fin: Rutas REST de cotizaciones