from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import CarForm
from .models import Car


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
    pass