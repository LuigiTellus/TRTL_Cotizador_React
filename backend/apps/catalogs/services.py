from .models import (
    SapModule,
    FunctionalActivity,
    Methodology,
    MethodologyPhase,
)


def get_active_modules():
    return SapModule.objects.filter(active=True)


def get_active_functional_activities(module_code=None):
    activities = FunctionalActivity.objects.filter(
        active=True,
        module__active=True,
    ).select_related("module")

    if module_code is not None:
        activities = activities.filter(module__code=module_code)

    return activities


def get_active_methodologies():
    return Methodology.objects.filter(active=True)


def get_active_methodology_phases(methodology_code=None):
    phases = MethodologyPhase.objects.filter(
        active=True,
        methodology__active=True,
    ).select_related("methodology")

    if methodology_code is not None:
        phases = phases.filter(
            methodology__code=methodology_code
        )

    return phases