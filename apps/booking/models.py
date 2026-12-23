from django.conf import settings
from django.db import models


class Service(models.Model):
    name = models.CharField("Название", max_length=80, unique=True)
    description = models.TextField("Описание", blank=True)
    base_price = models.DecimalField("Цена, сом", max_digits=10, decimal_places=2)
    duration_minutes = models.PositiveSmallIntegerField("Длительность, мин")
    is_active = models.BooleanField(default=True)
    image = models.ImageField("Картинка", upload_to="services/", blank=True)

    def __str__(self):
        return f"{self.name} — {self.base_price} сом, {self.duration_minutes} мин"


class Bay(models.Model):
    name = models.CharField("Пост", max_length=40, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает"
        CONFIRMED = "confirmed", "Подтверждена"
        IN_PROGRESS = "in_progress", "В работе"
        DONE = "done", "Завершена"
        CANCELLED = "cancelled", "Отменена"

    BUSY = (Status.PENDING, Status.CONFIRMED, Status.IN_PROGRESS)
    TRANSITIONS = {
        Status.PENDING: (Status.CONFIRMED, Status.CANCELLED),
        Status.CONFIRMED: (Status.IN_PROGRESS, Status.CANCELLED),
        Status.IN_PROGRESS: (Status.DONE,),
    }

    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="appointments")
    master = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="jobs")
    car = models.ForeignKey("garage.Car", on_delete=models.PROTECT, related_name="appointments")
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    bay = models.ForeignKey(Bay, on_delete=models.PROTECT)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    price = models.DecimalField(max_digits=10, decimal_places=2)   # фиксируется при записи
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    complaint = models.TextField("Жалоба", blank=True)

    class Meta:
        ordering = ["-start_at"]
        indexes = [models.Index(fields=["bay", "start_at"])]
        constraints = [
            models.CheckConstraint(condition=models.Q(end_at__gt=models.F("start_at")), name="end_after_start"),
        ]

    def change_status(self, new):
        if new not in self.TRANSITIONS.get(self.status, ()):
            raise ValueError("Такой переход статуса запрещён.")
        self.status = new
        self.save(update_fields=["status"])