from datetime import datetime, time, timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Appointment, Bay


def free_slots(bay, service, day):
    slot = timezone.make_aware(datetime.combine(day, time(9)))
    close = timezone.make_aware(datetime.combine(day, time(18)))
    length = timedelta(minutes=service.duration_minutes)
    busy = list(Appointment.objects.filter(
        bay=bay, status__in=Appointment.BUSY, start_at__lt=close, end_at__gt=slot,
    ).values_list("start_at", "end_at"))
    result = []
    while slot + length <= close:
        if slot > timezone.now() and not any(slot < e and slot + length > s for s, e in busy):
            result.append(slot)
        slot += timedelta(minutes=30)
    return result


@transaction.atomic
def create_appointment(client, car, service, bay, start, complaint=""):
    if car.owner_id != client.id:
        raise ValidationError("Это не ваш автомобиль.")
    Bay.objects.select_for_update().get(pk=bay.pk)   # очередь к посту
    if start not in free_slots(bay, service, timezone.localtime(start).date()):
        raise ValidationError("Это время уже занято.")
    return Appointment.objects.create(
        client=client, car=car, service=service, bay=bay, complaint=complaint,
        start_at=start, end_at=start + timedelta(minutes=service.duration_minutes),
        price=service.base_price,
    )