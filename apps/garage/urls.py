from django.urls import path

from . import views

urlpatterns = [
    path("cars/", views.CarList.as_view(), name="car_list"),
    path("cars/<int:pk>/", views.car_detail, name="car_detail"),
    path("cars/<int:pk>/photos/", views.photo_add, name="photo_add"),
    path("photos/<int:pk>/delete/", views.photo_delete, name="photo_delete"),
    path("cars/add/", views.CarCreate.as_view(), name="car_add"),
    path("cars/<int:pk>/edit/", views.CarUpdate.as_view(), name="car_edit"),
    path("cars/<int:pk>/delete/", views.CarDelete.as_view(), name="car_delete"),
]