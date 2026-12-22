from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import LoginForm, RegisterForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Sum
from django.views.generic import UpdateView

from apps.workorders.models import WorkOrder

from .forms import ProfileForm
from .models import User


class ProfileView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = ProfileForm
    template_name = "users/profile.html"
    success_url = reverse_lazy("profile")
    success_message = "Профиль сохранён."

    def get_object(self):
        return User.objects.get(pk=self.request.user.pk)

    def get_context_data(self, **kwargs):
        orders = WorkOrder.objects.filter(appointment__client=self.request.user, status="closed")
        return super().get_context_data(
            cars=self.request.user.cars.count(),
            visits=orders.count(),
            spent=orders.aggregate(s=Sum("total"))["s"] or 0,
            **kwargs,
        )


class PasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = "users/password.html"
    success_url = reverse_lazy("profile")
    success_message = "Пароль изменён."


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "users/register.html"
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class UserLoginView(LoginView):
    authentication_form = LoginForm
    template_name = "users/login.html"
    redirect_authenticated_user = True