from django.test import TestCase
from django.urls import reverse

from .models import User


class RegisterTests(TestCase):
    def test_cannot_choose_role(self):
        response = self.client.post(reverse("register"), {
            "first_name": "Test", "email": "A@test.kg", "role": "admin",
            "password1": "Str0ng-pass-123", "password2": "Str0ng-pass-123",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(User.objects.get(email="a@test.kg").role, User.Role.CLIENT)