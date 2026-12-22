from django.db import transaction

from apps.booking.models import Appointment

from .models import WorkOrder


def open_order(pk):
    order = WorkOrder.objects.select_for_update().get(pk=pk)
    if order.status != WorkOrder.Status.OPEN:
        raise ValueError("Закрытый заказ изменить нельзя.")
    return order


@transaction.atomic
def start_job(pk, mileage):
    item = Appointment.objects.select_for_update().get(pk=pk)
    if mileage < item.car.mileage:
        raise ValueError("Пробег не может быть меньше прошлого.")
    item.change_status(Appointment.Status.IN_PROGRESS)
    return WorkOrder.objects.create(appointment=item, mileage=mileage)


@transaction.atomic
def close_order(pk):
    order = open_order(pk)
    items = list(order.items.all())
    if not items:
        raise ValueError("Добавьте хотя бы одну работу.")
    order.total = sum(i.cost for i in items)
    order.status = WorkOrder.Status.CLOSED
    order.save()
    order.appointment.change_status(Appointment.Status.DONE)
    car = order.appointment.car
    car.mileage = max(car.mileage, order.mileage)
    car.save(update_fields=["mileage"])