from django.db.models import Q

from .models import Appointment

ARCHIVED = (Appointment.Status.DONE, Appointment.Status.CANCELLED)


def filter_appointments(request, items):
    """Поиск, вкладки «Активные / Архив», новые записи сверху."""
    q = request.GET.get("q", "").strip()
    tab = "archive" if request.GET.get("tab") == "archive" else "active"
    for word in q.split():
        items = items.filter(
            Q(car__make__icontains=word) | Q(car__model__icontains=word) | Q(car__plate__icontains=word)
            | Q(service__name__icontains=word) | Q(client__email__icontains=word)
        )
    counts = {"active": items.exclude(status__in=ARCHIVED).count(), "archive": items.filter(status__in=ARCHIVED).count()}
    items = items.filter(status__in=ARCHIVED) if tab == "archive" else items.exclude(status__in=ARCHIVED)
    pay = request.GET.get("pay", "")
    if tab != "archive" or pay not in ("paid", "unpaid"):
        pay = ""
    if pay:
        items = items.filter(order__status="closed", order__paid_at__isnull=(pay == "unpaid"))
    return items.order_by("-pk"), {"q": q, "tab": tab, "counts": counts, "pay": pay}
