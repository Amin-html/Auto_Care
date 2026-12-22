from django.contrib.auth.views import LogoutView
from django.urls import path

from .views import RegisterView, UserLoginView, ProfileView, PasswordView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("profile/password/", PasswordView.as_view(), name="password"),
]