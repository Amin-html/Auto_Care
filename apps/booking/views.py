from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .filters import filter_appointments
from .forms import BookingForm, SlotForm
from .models import Appointment, Service
from .services import create_appointment, free_slots


def service_list(request):
    return render(request, "booking/services.html", {"services": Service.objects.filter(is_active=True)})


@login_required
def book(request):
    form = BookingForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            create_appointment(request.user, **data)
        except ValidationError as error:
            form.add_error(None, error)
        else:
            messages.success(request, "Вы записаны. Ждите подтверждения.")
            return redirect("my_appointments")

    picker = SlotForm(request.GET or None)
    slots = free_slots(picker.cleaned_data["bay"], picker.cleaned_data["service"], picker.cleaned_data["date"]) if picker.is_valid() else None
    return render(request, "booking/book.html", {"picker": picker, "form": form, "slots": slots})


@login_required
def my_appointments(request):
    items = request.user.appointments.select_related("car", "service", "bay", "order")
    items, context = filter_appointments(request, items)
    page = Paginator(items, 10).get_page(request.GET.get("page"))
    return render(request, "booking/my.html", {"page": page, **context})


@require_POST
@login_required
def cancel(request, pk):
    item = get_object_or_404(Appointment, pk=pk, client=request.user)
    try:
        if item.status == Appointment.Status.IN_PROGRESS:
            raise ValueError("Работа уже началась.")
        item.change_status(Appointment.Status.CANCELLED)
        messages.success(request, "Запись отменена.")
    except ValueError as error:
        messages.error(request, str(error))
    return redirect("my_appointments")