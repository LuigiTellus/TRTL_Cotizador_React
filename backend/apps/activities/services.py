from decimal import Decimal

from django.db import transaction
from django.db.models import Sum

from .models import (
    Activity,
    ActivityComment,
    ActivityProgress,
    ActivityStatusHistory,
    TimeEntry,
)


@transaction.atomic
def register_progress(
    *,
    activity,
    progress,
    registered_by,
    comment="",
):
    progress_record = ActivityProgress.objects.create(
        activity=activity,
        progress=progress,
        registered_by=registered_by,
        comment=comment,
    )

    activity.progress = progress

    if progress == 100:
        activity.status = Activity.Status.COMPLETED
    elif (
        progress > 0
        and activity.status == Activity.Status.NEW
    ):
        activity.status = Activity.Status.IN_PROGRESS

    activity.save(
        update_fields=[
            "progress",
            "status",
            "updated_at",
        ]
    )

    return progress_record


@transaction.atomic
def register_comment(
    *,
    activity,
    author,
    comment,
):
    return ActivityComment.objects.create(
        activity=activity,
        author=author,
        comment=comment,
    )


@transaction.atomic
def register_time(
    *,
    activity,
    hours,
    registered_by,
    work_date=None,
    description="",
):
    time_entry_data = {
        "activity": activity,
        "hours": hours,
        "registered_by": registered_by,
        "description": description,
    }

    if work_date is not None:
        time_entry_data["work_date"] = work_date

    time_entry = TimeEntry.objects.create(
        **time_entry_data
    )

    total_hours = (
        activity.time_entries.aggregate(
            total=Sum("hours")
        )["total"]
        or Decimal("0.00")
    )

    activity.registered_hours = total_hours

    activity.save(
        update_fields=[
            "registered_hours",
            "updated_at",
        ]
    )

    return time_entry


@transaction.atomic
def change_status(
    *,
    activity,
    new_status,
    changed_by,
    comment="",
):
    if new_status not in Activity.Status.values:
        raise ValueError(
            "El estado indicado no es válido."
        )

    previous_status = activity.status

    if previous_status == new_status:
        return None

    history = ActivityStatusHistory.objects.create(
        activity=activity,
        previous_status=previous_status,
        new_status=new_status,
        changed_by=changed_by,
        comment=comment,
    )

    activity.status = new_status

    if new_status == Activity.Status.COMPLETED:
        activity.progress = 100

    activity.save(
        update_fields=[
            "status",
            "progress",
            "updated_at",
        ]
    )

    return history