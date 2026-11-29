from pathlib import Path

p = Path("core/views_customer.py")
c = p.read_text(encoding="utf-8")

if "def pay_now(" in c:
    print("[SKIP] pay_now view tayari ipo")
    raise SystemExit(0)

new_view = '''

@require_http_methods(["POST"])
def pay_now(request, order_id):
    """Anzisha malipo ya AzamPay kwa order iliyochagua 'Pay Now'."""
    import uuid
    from azampay import AzamPay
    from .models import Order, Payment

    order = get_object_or_404(Order, id=order_id)
    phone = request.POST.get("phone", "").strip()
    provider = request.POST.get("provider", "Mpesa").strip()

    if not phone:
        messages.error(request, "Tafadhali ingiza namba ya simu.")
        return redirect("order_confirmation", order_id=order.id)

    # Tengeneza external_id ya kipekee
    external_id = str(uuid.uuid4())

    # Hifadhi Payment ya PENDING kabla ya kutuma kwa AzamPay
    payment = Payment.objects.create(
        order=order,
        restaurant=order.restaurant,
        method="M_PESA" if provider.lower() == "mpesa" else "AIRTEL" if provider.lower() == "airtel" else "CASH",
        amount=order.total_amount,
        status="PENDING",
        azampay_external_id=external_id,
    )

    try:
        response, ref = AzamPay.mno_checkout(
            mobile_number=phone,
            amount=int(order.total_amount),
            currency="TZS",
            provider=provider,
            external_id=external_id,
        )

        # AzamPay inaweza kurudisha response ya mafanikio au kosa
        if response and isinstance(response, dict) and response.get("success"):
            messages.success(request, "Ombi la malipo limetumwa kwenye simu yako. Tafadhali thibitisha.")
        else:
            # Kama response inaonyesha kosa, weka payment kama FAILED
            payment.status = "FAILED"
            payment.save()
            messages.error(request, f"Malipo hayakuanza: {response}")

    except Exception as e:
        payment.status = "FAILED"
        payment.save()
        messages.error(request, f"Hitilafu ya mtandao: {str(e)}")

    return redirect("order_confirmation", order_id=order.id)


@csrf_exempt
@require_http_methods(["POST"])
def azampay_callback(request):
    """Webhook ya AzamPay - inaitwa na AzamPay baada ya malipo kukamilika."""
    import json
    from .models import Payment, Order
    from django.utils import timezone

    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return HttpResponse("Server error", status=500)

    if not data or "utilityref" not in data or "transactionstatus" not in data:
        return HttpResponse("Invalid payload", status=400)

    utility_ref = data["utilityref"]  # Hii ni external_id yetu
    status = data["transactionstatus"].lower()

    # Tafuta payment kwa external_id
    payment = Payment.objects.filter(azampay_external_id=utility_ref).first()
    if not payment:
        return HttpResponse("Transaction not found", status=404)

    if status == "success":
        payment.status = "PAID"
        payment.confirmed_at = timezone.now()
        payment.provider_ref = data.get("transid", "")
        payment.save()

        # Sasisha order
        order = payment.order
        order.payment_status = "PAID"
        order.save()

        messages.success(request, "Malipo yamekamilika!")
    else:
        payment.status = "FAILED"
        payment.save()
        messages.error(request, "Malipo hayakufanikiwa.")

    return HttpResponse("OK", status=200)

'''

# Ongeza imports zinazohitajika juu ya file (kama hazipo)
if "from django.views.decorators.http import require_http_methods" not in c:
    c = c.replace(
        "from django.http import HttpResponseForbidden",
        "from django.http import HttpResponseForbidden, HttpResponse\nfrom django.views.decorators.http import require_http_methods\nfrom django.views.decorators.csrf import csrf_exempt"
    )

c = c.rstrip() + new_view
p.write_text(c, encoding="utf-8")
print("[OK] pay_now + azampay_callback views zimeongezwa")
