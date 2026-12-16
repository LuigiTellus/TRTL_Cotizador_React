from django.contrib import admin

from .models import (
    Activity,
    ActivityComment,
    ActivityProgress,
    ActivityStatusHistory,
    TimeEntry,
)


class ActivityProgressInline(admin.TabularInline):
    model = ActivityProgress
    extra = 0
    readonly_fields = (
        "created_at",
        "updated_at",
    )


class ActivityCommentInline(admin.TabularInline):
    model = ActivityComment
    extra = 0
    readonly_fields = (
        "created_at",
        "updated_at",
    )


class TimeEntryInline(admin.TabularInline):
    model = TimeEntry
    extra = 0
    readonly_fields = (
        "created_at",
        "updated_at",
    )


class ActivityStatusHistoryInline(
    admin.TabularInline
):
    model = ActivityStatusHistory
    extra = 0

    readonly_fields = (
        "previous_status",
        "new_status",
        "comment",
        "changed_by",
        "created_at",
        "updated_at",
    )

    can_delete = False


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "title",
        "responsible",
        "priority",
        "status",
        "progress",
        "start_date",
        "due_date",
    )

    list_filter = (
        "status",
        "priority",
        "start_date",
        "due_date",
    )

    search_fields = (
        "code",
        "title",
        "description",
        "responsible__username",
        "responsible__first_name",
        "responsible__last_name",
    )

    readonly_fields = (
        "code",
        "created_at",
        "updated_at",
    )

    ordering = (
        "due_date",
        "-created_at",
    )

    inlines = (
        ActivityProgressInline,
        ActivityCommentInline,
        TimeEntryInline,
        ActivityStatusHistoryInline,
    )


@admin.register(ActivityProgress)
class ActivityProgressAdmin(admin.ModelAdmin):
    list_display = (
        "activity",
        "progress",
        "registered_by",
        "created_at",
    )

    list_filter = (
        "progress",
        "created_at",
    )

    search_fields = (
        "activity__code",
        "activity__title",
        "comment",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(ActivityComment)
class ActivityCommentAdmin(admin.ModelAdmin):
    list_display = (
        "activity",
        "author",
        "created_at",
    )

    search_fields = (
        "activity__code",
        "activity__title",
        "comment",
        "author__username",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(TimeEntry)
class TimeEntryAdmin(admin.ModelAdmin):
    list_display = (
        "activity",
        "work_date",
        "hours",
        "registered_by",
    )

    list_filter = (
        "work_date",
    )

    search_fields = (
        "activity__code",
        "activity__title",
        "description",
        "registered_by__username",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(ActivityStatusHistory)
class ActivityStatusHistoryAdmin(
    admin.ModelAdmin
):
    list_display = (
        "activity",
        "previous_status",
        "new_status",
        "changed_by",
        "created_at",
    )

    list_filter = (
        "previous_status",
        "new_status",
        "created_at",
    )

    search_fields = (
        "activity__code",
        "activity__title",
        "comment",
        "changed_by__username",
    )

    readonly_fields = (
        "activity",
        "previous_status",
        "new_status",
        "comment",
        "changed_by",
        "created_at",
        "updated_at",
    )

    def has_add_permission(
        self,
        request,
    ):
        return False

    def has_change_permission(
        self,
        request,
        obj=None,
    ):
        return False