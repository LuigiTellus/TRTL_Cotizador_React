from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.utils import timezone

from apps.activities.models import Activity


User = get_user_model()


def get_team_members():
    active_statuses = [
        Activity.Status.NEW,
        Activity.Status.IN_PROGRESS,
        Activity.Status.ON_HOLD,
    ]

    today = timezone.localdate()

    return (
        User.objects
        .filter(is_active=True)
        .annotate(
            total_activities=Count(
                "assigned_activities",
                distinct=True,
            ),
            active_activities=Count(
                "assigned_activities",
                filter=Q(
                    assigned_activities__status__in=(
                        active_statuses
                    )
                ),
                distinct=True,
            ),
            overdue_activities=Count(
                "assigned_activities",
                filter=Q(
                    assigned_activities__status__in=(
                        active_statuses
                    ),
                    assigned_activities__due_date__lt=today,
                ),
                distinct=True,
            ),
        )
        .order_by(
            "first_name",
            "last_name",
            "username",
        )
    )


def get_member_workload(user):
    return {
        "total": user.assigned_activities.count(),
        "new": user.assigned_activities.filter(
            status=Activity.Status.NEW
        ).count(),
        "in_progress": user.assigned_activities.filter(
            status=Activity.Status.IN_PROGRESS
        ).count(),
        "on_hold": user.assigned_activities.filter(
            status=Activity.Status.ON_HOLD
        ).count(),
        "completed": user.assigned_activities.filter(
            status=Activity.Status.COMPLETED
        ).count(),
        "overdue": user.assigned_activities.filter(
            due_date__lt=timezone.localdate()
        ).exclude(
            status__in=[
                Activity.Status.COMPLETED,
                Activity.Status.CANCELLED,
            ]
        ).count(),
    }