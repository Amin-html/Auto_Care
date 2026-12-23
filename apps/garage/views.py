from io import BytesIO
from uuid import uuid4

from django import forms
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from PIL import Image, ImageOps

from .forms import CarForm
from .models import Car, CarPhoto


class OwnCarsMixin(LoginRequiredMixin):
    success_url = reverse_lazy("car_list")

    def get_queryset(self):
        return Car.objects.filter(owner=self.request.user)   # чужая машина = 404


class CarList(OwnCarsMixin, ListView):
    paginate_by = 9

    def get_queryset(self):
        cars = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            cars = cars.filter(Q(make__icontains=q) | Q(model__icontains=q) | Q(plate__icontains=q))
        return cars


class CarCreate(OwnCarsMixin, CreateView):
    model = Car
    form_class = CarForm

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class CarUpdate(OwnCarsMixin, UpdateView):
    form_class = CarForm


class CarDelete(OwnCarsMixin, DeleteView):
    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "Нельзя удалить: у машины есть записи.")
            return redirect("car_list")


MAX_PHOTOS = 6


@login_required
def car_detail(request, pk):
    car = get_object_or_404(request.user.cars, pk=pk)
    orders = (car.appointments.filter(order__status="closed")
              .select_related("service", "order").order_by("-start_at"))
    return render(request, "garage/car_detail.html", {"car": car, "orders": orders, "max_photos": MAX_PHOTOS})


@require_POST
@login_required
def photo_add(request, pk):
    car = get_object_or_404(request.user.cars, pk=pk)
    for upload in request.FILES.getlist("photos")[: MAX_PHOTOS - car.photos.count()]:
        try:
            if upload.size > 5 * 1024 * 1024:
                raise ValidationError("Файл больше 5 МБ.")
            forms.ImageField().clean(upload)
        except ValidationError as error:
            messages.error(request, f"{upload.name}: {error.messages[0]}")
            continue
        upload.seek(0)
        img = ImageOps.fit(ImageOps.exif_transpose(Image.open(upload)).convert("RGB"), (1200, 900))
        buffer = BytesIO()
        img.save(buffer, "JPEG", quality=85)
        CarPhoto.objects.create(car=car, image=ContentFile(buffer.getvalue(), name=f"{uuid4().hex}.jpg"))
    return redirect("car_detail", pk=pk)


@require_POST
@login_required
def photo_delete(request, pk):
    photo = get_object_or_404(CarPhoto, pk=pk, car__owner=request.user)
    car_id = photo.car_id
    photo.delete()
    return redirect("car_detail", pk=car_id)
