import os

from apps.users.models import User
from django.core.management.base import BaseCommand

from apps.booking.models import Bay, Service


class Command(BaseCommand):
    def handle(self, *args, **options):
        for name, price, minutes in [
            ("Диагностика", 1500, 60), ("Замена масла", 2000, 30), ("Тормозная система", 2500, 90),
            ("Шиномонтаж", 1200, 60), ("Развал-схождение", 1800, 60), ("Замена фильтров", 900, 30),
        ]:
            Service.objects.get_or_create(name=name, defaults={"base_price": price, "duration_minutes": minutes})
        for name in ("Пост 1", "Пост 2"):
            Bay.objects.get_or_create(name=name)
        self.stdout.write("Демоданные загружены.")

        password = os.getenv("DEMO_PASSWORD")
        if password:
            for role in ("admin", "manager", "master", "client"):
                email = f"{role}@test.kg"
                if not User.objects.filter(email=email).exists():
                    create = User.objects.create_superuser if role == "admin" else User.objects.create_user
                    create(email, password, role=role)