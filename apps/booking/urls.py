from django.urls import path

from . import views

urlpatterns = [
    path("services/", views.service_list, name="service_list"),
    path("appointments/new/", views.book, name="book"),
    path("appointments/", views.my_appointments, name="my_appointments"),
    path("appointments/<int:pk>/cancel/", views.cancel, name="cancel"),
]