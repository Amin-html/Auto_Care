from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class WorkOrder(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Открыт"
        CLOSED = "closed", "Закрыт"

    appointment = models.OneToOneField("booking.Appointment", on_delete=models.PROTECT, related_name="order")
    mileage = models.PositiveIntegerField("Пробег")
    status = models.CharField(max_length=6, choices=Status.choices, default=Status.OPEN)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_at = models.DateTimeField(null=True, blank=True)


class WorkItem(models.Model):
    order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="items")
    title = models.CharField("Работа", max_length=120)
    quantity = models.PositiveIntegerField("Кол-во", validators=[MinValueValidator(1)])
    unit_price = models.DecimalField("Цена", max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])

    @property
    def cost(self):
        return self.quantity * self.unit_price