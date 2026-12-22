from django.test import TestCase
from django.urls import reverse

from apps.users.models import User

from .models import Car


class CarAccessTests(TestCase):
    def test_foreign_car_is_hidden(self):
        owner = User.objects.create_user("a@test.kg", "pass-12345")
        other = User.objects.create_user("b@test.kg", "pass-12345")
        car = Car.objects.create(owner=owner, make="BMW", model="M3", year=2020, plate="01KG1", mileage=100)
        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse("car_edit", args=[car.pk])).status_code, 404)  