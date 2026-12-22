import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import WorkOrder


def mark_paid(session):
    if session.payment_status != "paid" or session.currency != "kgs":
        return
    order = WorkOrder.objects.filter(pk=session.client_reference_id, status="closed").first()
    if order and session.amount_total == int(order.total * 100):
        WorkOrder.objects.filter(pk=order.pk, paid_at=None).update(paid_at=timezone.now())


@require_POST
@login_required
def pay(request, pk):
    order = get_object_or_404(WorkOrder, pk=pk, appointment__client=request.user, status="closed", paid_at=None)
    if not settings.STRIPE_SECRET_KEY.startswith("sk_test_"):   # только демо-режим
        messages.error(request, "Оплата сейчас недоступна.")
        return redirect("order", pk=pk)
    back = request.build_absolute_uri(reverse("order", args=[pk]))
    try:
        session = stripe.checkout.Session.create(
            api_key=settings.STRIPE_SECRET_KEY,
            mode="payment",
            client_reference_id=str(pk),
            line_items=[{
                "quantity": 1,
                "price_data": {
                    "currency": "kgs",
                    "unit_amount": int(order.total * 100),   # в тыйынах
                    "product_data": {"name": f"AutoCare, заказ-наряд №{pk}"},
                },
            }],
            success_url=request.build_absolute_uri(reverse("pay_done")) + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=back,
        )
    except stripe.StripeError:
        messages.error(request, "Не удалось связаться с платёжной системой.")
        return redirect("order", pk=pk)
    return redirect(session.url)


@login_required
def pay_done(request):
    try:
        session = stripe.checkout.Session.retrieve(
            request.GET.get("session_id", ""), api_key=settings.STRIPE_SECRET_KEY)
    except stripe.StripeError:
        messages.error(request, "Не удалось проверить оплату.")
        return redirect("my_appointments")
    order = get_object_or_404(WorkOrder, pk=session.client_reference_id, appointment__client=request.user)
    mark_paid(session)
    return redirect("order", pk=order.pk)


@csrf_exempt
@require_POST
def webhook(request):
    try:
        event = stripe.Webhook.construct_event(
            request.body, request.headers.get("Stripe-Signature", ""), settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.SignatureVerificationError):
        return HttpResponse(status=400)
    if event["type"] == "checkout.session.completed":
        mark_paid(event["data"]["object"])
    return HttpResponse(status=200)