from . import payments
from django.urls import path

from . import views

urlpatterns = [
    path("dispatch/", views.dispatch, name="dispatch"),
    path("appointments/<int:pk>/start/", views.start, name="start"),
    path("appointments/<int:pk>/<str:action>/", views.decide, name="decide"),
    path("jobs/", views.jobs, name="jobs"),
    path("work-orders/<int:pk>/", views.order, name="order"),
    path("work-orders/<int:pk>/pay/", payments.pay, name="pay"),
    path("work-orders/<int:pk>/<str:action>/", views.order_action, name="order_action"),
    path("cars/<int:pk>/history/", views.car_history, name="car_history"),
    path("payments/done/", payments.pay_done, name="pay_done"),
    path("stripe/webhook/", payments.webhook, name="stripe_webhook"),
]