from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Car(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cars")
    make = models.CharField("Марка", max_length=40)
    model = models.CharField("Модель", max_length=40)
    year = models.PositiveSmallIntegerField("Год", validators=[MinValueValidator(1950), MaxValueValidator(2027)])
    plate = models.CharField("Госномер", max_length=15, unique=True)
    mileage = models.PositiveIntegerField("Пробег, км")
    photo = models.ImageField("Фото", upload_to="cars/", blank=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.make} {self.model} ({self.plate})"


class CarPhoto(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField("Фото", upload_to="cars/")
