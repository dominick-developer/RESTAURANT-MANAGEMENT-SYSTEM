"""Payment waiting + status polling views."""
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Order, Payment


def payment_waiting(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    payment = order.payments.order_by("-created_at").first()

    if not payment:
        return redirect("order_confirmation", order_id=order.id)

    if payment.status == "PAID":
        return redirect("order_confirmation", order_id=order.id)

    return render(request, "core/payment_waiting.html", {
        "order": order,
        "payment": payment,
    })


def payment_status(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)
    return JsonResponse({
        "status": payment.status,
        "order_id": str(payment.order_id),
        "amount": float(payment.amount),
        "provider_ref": payment.provider_ref or "",
    })