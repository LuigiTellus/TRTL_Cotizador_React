from django.db.models import Q

from .models import Client


def get_clients(
    search="",
    status="",
    date_order="",
    minimum_id=None,
    maximum_id=None,
):
    clients = Client.objects.all()

    if search:
        search_filter = (
            Q(name__icontains=search)
            | Q(comment__icontains=search)
        )

        if str(search).isdigit():
            search_filter |= Q(pk=int(search))

        clients = clients.filter(search_filter)

    if status:
        clients = clients.filter(status=status)

    if minimum_id is not None:
        clients = clients.filter(pk__gte=minimum_id)

    if maximum_id is not None:
        clients = clients.filter(pk__lte=maximum_id)

    if date_order == "recent":
        clients = clients.order_by("-entry_date")
    elif date_order == "oldest":
        clients = clients.order_by("entry_date")

    return clients