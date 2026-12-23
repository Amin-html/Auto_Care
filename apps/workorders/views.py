from collections import defaultdict
from decimal import Decimal
from functools import wraps

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.booking.models import Appointment, Bay
from apps.users.models import User

from .models import WorkItem, WorkOrder
from .services import close_order, open_order, start_job

MANAGERS = (User.Role.MANAGER, User.Role.ADMIN)


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def inner(request, *args, **kwargs):
            if request.user.role not in roles:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return inner
    return decorator


class ItemForm(forms.ModelForm):
    class Meta:
        model = WorkItem
        fields = ("title", "quantity", "unit_price")


@role_required(*MANAGERS)
def dispatch(request):
    items = Appointment.objects.select_related("client", "car", "service", "bay", "master").order_by("start_at")
    status = request.GET.get("status", "")
    if status:
        items = items.filter(status=status)

    closed_orders = (
        WorkOrder.objects.filter(status="closed")
        .select_related("appointment")
    )
    by_month = defaultdict(lambda: {"total": Decimal("0"), "count": 0, "paid": Decimal("0")})
    total_revenue = Decimal("0")

    for order in closed_orders:
        val = order.total or Decimal("0")
        total_revenue += val
        m = order.appointment.start_at.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        by_month[m]["total"] += val
        by_month[m]["count"] += 1
        if order.paid_at:
            by_month[m]["paid"] += val

    months = [
        {"month": m, **data}
        for m, data in sorted(by_month.items(), key=lambda x: x[0], reverse=True)[:12]
    ]

    return render(request, "workorders/dispatch.html", {
        "months": months,
        "top": max((m["total"] for m in months), default=0),
        "page": Paginator(items, 10).get_page(request.GET.get("page")),
        "status": status,
        "statuses": Appointment.Status.choices,
        "masters": User.objects.filter(role=User.Role.MASTER, is_active=True),
        "bays": Bay.objects.annotate(load=Count("appointment", filter=Q(appointment__status__in=Appointment.BUSY))),
        "revenue": total_revenue,
    })


@require_POST
@role_required(*MANAGERS)
@transaction.atomic
def decide(request, pk, action):
    item = get_object_or_404(Appointment.objects.select_for_update(), pk=pk)
    try:
        if action == "confirm":
            master = User.objects.filter(pk=request.POST.get("master") or None, role=User.Role.MASTER).first()
            if not master:
                raise ValueError("Выберите мастера.")
            item.change_status(Appointment.Status.CONFIRMED)
            item.master = master
            item.save(update_fields=["master"])
        elif action == "cancel":
            item.change_status(Appointment.Status.CANCELLED)
        else:
            raise Http404
    except ValueError as error:
        messages.error(request, str(error))
    return redirect("dispatch")


@role_required(User.Role.MASTER)
def jobs(request):
    items = request.user.jobs.filter(status__in=["confirmed", "in_progress"]).order_by("start_at")
    return render(request, "workorders/jobs.html", {"items": items})


@require_POST
@role_required(User.Role.MASTER)
def start(request, pk):
    item = get_object_or_404(Appointment, pk=pk, master=request.user)
    try:
        mileage = forms.IntegerField(min_value=0).clean(request.POST.get("mileage"))
        return redirect("order", pk=start_job(item.pk, mileage).pk)
    except ValidationError as error:
        messages.error(request, error.messages[0])
    except ValueError as error:
        messages.error(request, str(error))
    return redirect("jobs")


@login_required
def order(request, pk):
    obj = get_object_or_404(WorkOrder.objects.select_related("appointment__car", "appointment__service"), pk=pk)
    a, user = obj.appointment, request.user
    if user.id not in (a.client_id, a.master_id) and user.role not in MANAGERS:
        raise Http404
    can_edit = user.id == a.master_id and user.role == User.Role.MASTER and obj.status == "open"
    return render(request, "workorders/order.html", {"order": obj, "can_edit": can_edit, "form": ItemForm()})


@require_POST
@role_required(User.Role.MASTER)
def order_action(request, pk, action):
    get_object_or_404(WorkOrder, pk=pk, appointment__master=request.user)
    try:
        with transaction.atomic():
            if action == "add":
                obj = open_order(pk)
                form = ItemForm(request.POST)
                if not form.is_valid():
                    raise ValueError("Проверьте поля: количество и цена должны быть больше нуля.")
                form.instance.order = obj
                form.save()
            elif action == "remove":
                open_order(pk).items.filter(pk=request.POST.get("item")).delete()
            elif action == "close":
                close_order(pk)
            else:
                raise Http404
    except ValueError as error:
        messages.error(request, str(error))
    return redirect("order", pk=pk)


@login_required
def car_history(request, pk):
    car = get_object_or_404(request.user.cars, pk=pk)
    orders = WorkOrder.objects.filter(appointment__car=car, status="closed").order_by("-appointment__start_at")
    return render(request, "workorders/history.html", {"car": car, "orders": orders})
