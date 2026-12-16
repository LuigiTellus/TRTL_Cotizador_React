from django.db.models import Avg, Count, Q, Sum
from django.utils import timezone

from apps.activities.models import Activity


def get_dashboard_summary():
    today = timezone.localdate()

    active_statuses = [
        Activity.Status.NEW,
        Activity.Status.IN_PROGRESS,
        Activity.Status.ON_HOLD,
    ]

    summary = Activity.objects.aggregate(
        total=Count("id"),
        new=Count(
            "id",
            filter=Q(
                status=Activity.Status.NEW
            ),
        ),
        in_progress=Count(
            "id",
            filter=Q(
                status=Activity.Status.IN_PROGRESS
            ),
        ),
        on_hold=Count(
            "id",
            filter=Q(
                status=Activity.Status.ON_HOLD
            ),
        ),
        completed=Count(
            "id",
            filter=Q(
                status=Activity.Status.COMPLETED
            ),
        ),
        cancelled=Count(
            "id",
            filter=Q(
                status=Activity.Status.CANCELLED
            ),
        ),
        overdue=Count(
            "id",
            filter=Q(
                status__in=active_statuses,
                due_date__lt=today,
            ),
        ),
        average_progress=Avg("progress"),
        total_registered_hours=Sum(
            "registered_hours"
        ),
    )

    summary["average_progress"] = round(
        summary["average_progress"] or 0,
        2,
    )

    summary["total_registered_hours"] = (
        summary["total_registered_hours"] or 0
    )

    return summary


def get_activities_by_status():
    return list(
        Activity.objects.values(
            "status"
        ).annotate(
            total=Count("id")
        ).order_by(
            "status"
        )
    )


def get_activities_by_priority():
    return list(
        Activity.objects.values(
            "priority"
        ).annotate(
            total=Count("id")
        ).order_by(
            "priority"
        )
    )


def get_recent_activities(limit=5):
    return Activity.objects.select_related(
        "responsible",
        "created_by",
    ).order_by(
        "-updated_at"
    )[:limit]