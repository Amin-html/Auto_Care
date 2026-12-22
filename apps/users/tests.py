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

class ProfileTests(TestCase):
    def test_cannot_raise_own_role(self):
        user = User.objects.create_user("p@test.kg", "pass-12345")
        self.client.force_login(user)
        self.client.post(reverse("profile"), {"first_name": "A", "role": "admin"})
        user.refresh_from_db()
        self.assertEqual((user.first_name, user.role), ("A", "client"))