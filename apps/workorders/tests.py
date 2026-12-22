from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.booking.models import Appointment, Bay, Service
from apps.garage.models import Car
from apps.users.models import User

from .models import WorkItem
from .services import close_order, open_order, start_job


class WorkOrderTests(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user("c@test.kg", "pass-12345")
        car = Car.objects.create(owner=self.client_user, make="BMW", model="M3", year=2020, plate="1", mileage=10)
        now = timezone.now()
        self.item = Appointment.objects.create(
            client=self.client_user, car=car, bay=Bay.objects.create(name="1"),
            service=Service.objects.create(name="Масло", base_price=1, duration_minutes=30),
            start_at=now, end_at=now + timedelta(minutes=30), price=1, status="confirmed",
        )

    def test_total_and_closed_order_is_locked(self):
        order = start_job(self.item.pk, 20)
        WorkItem.objects.create(order=order, title="Масло", quantity=2, unit_price=500)
        close_order(order.pk)
        order.refresh_from_db()
        self.assertEqual(order.total, 1000)
        with self.assertRaises(ValueError):
            open_order(order.pk)

    def test_forbidden_transition(self):
        with self.assertRaises(ValueError):
            self.item.change_status("done")

    def test_client_cannot_open_dispatch(self):
        self.client.force_login(self.client_user)
        self.assertEqual(self.client.get(reverse("dispatch")).status_code, 403)

class WebhookTests(TestCase):
    def test_fake_webhook_rejected(self):
        response = self.client.post(reverse("stripe_webhook"), "{}", content_type="application/json")
        self.assertEqual(response.status_code, 400)