from datetime import datetime, time, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.garage.models import Car
from apps.users.models import User

from .models import Bay, Service
from .services import create_appointment


class BookingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a@test.kg", "pass-12345")
        self.car = Car.objects.create(owner=self.user, make="BMW", model="M3", year=2020, plate="01KG1", mileage=1)
        self.service = Service.objects.create(name="Масло", base_price=2000, duration_minutes=60)
        self.bay1, self.bay2 = Bay.objects.create(name="1"), Bay.objects.create(name="2")
        day = timezone.localdate() + timedelta(days=1)
        self.start = timezone.make_aware(datetime.combine(day, time(10)))

    def book(self, bay, user=None):
        return create_appointment(user or self.user, self.car, self.service, bay, self.start)

    def test_overlap_only_on_same_bay(self):
        self.book(self.bay1)
        with self.assertRaises(ValidationError):
            self.book(self.bay1)
        self.book(self.bay2)

    def test_foreign_car_rejected(self):
        other = User.objects.create_user("b@test.kg", "pass-12345")
        with self.assertRaises(ValidationError):
            self.book(self.bay1, other)

class ListPagesTests(TestCase):
    def test_dispatch_and_my_appointments_open_with_filters(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_user("boss@test.kg", "pass12345!X", role="manager")
        self.client.force_login(user)
        for url in ("/dispatch/?q=bmw&tab=archive", "/dispatch/"):
            self.assertEqual(self.client.get(url).status_code, 200)
