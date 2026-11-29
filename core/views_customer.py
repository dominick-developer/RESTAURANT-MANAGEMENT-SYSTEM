"""
Views za mteja (customer). Zinafanya kazi tofauti na views za staff.
Flow: Scan QR → Menu → Cart → Chagua Malipo → Order → Tracking
"""
import uuid
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.http import HttpResponseForbidden, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

from .models import (
    TableQrToken, DiningSession, CustomerSession, Order, OrderItem,
    OrderStatusHistory, MenuItem, MenuItemVariant,
)


# ═══════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════
def _get_table_by_token(token):
    qr = TableQrToken.objects.select_related(
        "table__restaurant"
    ).filter(token=token, active=True).first()
    return qr.table if qr else None


def _get_or_create_customer_session(request, table, token):
    """
    Reuse customer_session kama ipo, au unda mpya.
    Inahakikisha dining_session ni OPEN.
    """
    # Dining session lazima iwe OPEN au tunaunda mpya
    dining_session, _ = DiningSession.objects.get_or_create(
        restaurant=table.restaurant, table=table, status="OPEN",
        defaults={},
    )

    # Try to reuse existing customer session from browser cookie
    cookie_key = f"cs_{token}"
    existing_id = request.session.get(cookie_key)
    if existing_id:
        cs = CustomerSession.objects.filter(
            id=existing_id, status="ACTIVE", dining_session=dining_session,
        ).first()
        if cs:
            return cs

    # Create new customer session
    cs = CustomerSession.objects.create(
        dining_session=dining_session, table=table,
    )
    request.session[cookie_key] = str(cs.id)
    return cs


def _get_lang(request):
    """Chagua lugha: SW (default) au EN. Inaweza kubadilishwa kwa ?lang="""
    lang = request.session.get("lang", "sw")
    q = request.GET.get("lang")
    if q in ("sw", "en"):
        request.session["lang"] = q
        lang = q
    return lang


# ═══════════════════════════════════════════════════
# MENU (entry point baada ya scan)
# ═══════════════════════════════════════════════════
def order_menu(request, token):
    table = _get_table_by_token(token)
    if not table:
        return render(request, "core/invalid_qr.html", status=404)

    if table.status == "OUT_OF_SERVICE":
        return render(request, "core/invalid_qr.html", status=403,
                      context={"reason": "Meza hii haifanyi kazi kwa sasa."})

    customer_session = _get_or_create_customer_session(request, table, token)
    lang = _get_lang(request)

    search = (request.GET.get("q") or "").strip()
    category_filter = request.GET.get("cat") or ""

    # Categories na items
    categories_qs = table.restaurant.categories.prefetch_related(
        "items__variants"
    ).filter(items__active=True, items__availability="AVAILABLE")

    if category_filter:
        categories_qs = categories_qs.filter(id=category_filter)

    if search:
        from django.db.models import Q
        categories_qs = categories_qs.filter(
            Q(items__name_en__icontains=search) | Q(items__name_sw__icontains=search)
        ).distinct()

    categories = list(categories_qs)

    # Cart summary
    cart = request.session.get(f"cart_{token}", {})
    cart_count = sum(line["quantity"] for line in cart.values())
    cart_total = sum(
        (Decimal(line["unit_price"]) * line["quantity"]) for line in cart.values()
    )

    # Recent orders for this customer session (for quick re-access)
    my_orders = customer_session.orders.exclude(status="CANCELLED").order_by("-created_at")[:5]

    return render(request, "core/order_menu.html", {
        "restaurant": table.restaurant,
        "table": table,
        "customer_session": customer_session,
        "categories": categories,
        "cart": cart,
        "cart_count": cart_count,
        "cart_total": cart_total,
        "lang": lang,
        "search": search,
        "category_filter": category_filter,
        "my_orders": my_orders,
    })


# ═══════════════════════════════════════════════════
# ADD TO CART
# ═══════════════════════════════════════════════════
def order_add(request, token, item_id):
    table = _get_table_by_token(token)
    if not table or request.method != "POST":
        return redirect("order_menu", token=token)

    item = get_object_or_404(
        MenuItem, id=item_id, restaurant=table.restaurant,
        active=True, availability="AVAILABLE",
    )
    variant_id = request.POST.get("variant_id") or None
    quantity = max(1, min(int(request.POST.get("quantity", 1)), 50))
    notes = (request.POST.get("notes") or "").strip()[:500]

    variant = None
    if variant_id:
        variant = MenuItemVariant.objects.filter(
            id=variant_id, item=item, active=True
        ).first()

    unit_price = item.price + (variant.price_delta if variant else Decimal("0"))
    line_key = f"{item.id}:{variant_id or 'base'}:{notes}"

    cart = request.session.get(f"cart_{token}", {})
    if line_key in cart:
        cart[line_key]["quantity"] = min(cart[line_key]["quantity"] + quantity, 50)
    else:
        cart[line_key] = {
            "item_id": str(item.id),
            "variant_id": str(variant.id) if variant else None,
            "name": item.name_en,
            "name_sw": item.name_sw or item.name_en,
            "variant_name": variant.name if variant else "",
            "unit_price": str(unit_price),
            "quantity": quantity,
            "notes": notes,
        }
    request.session[f"cart_{token}"] = cart
    messages.success(request, f"{item.name_en} imeongezwa kwenye cart.")
    return redirect("order_menu", token=token)


# ═══════════════════════════════════════════════════
# CART + CHECKOUT (payment method selection)
# ═══════════════════════════════════════════════════
def order_cart(request, token):
    table = _get_table_by_token(token)
    if not table:
        return render(request, "core/invalid_qr.html", status=404)

    lang = _get_lang(request)
    cart = request.session.get(f"cart_{token}", {})

    if not cart:
        messages.info(request, "Cart yako ni tupu. Anza kuagiza.")
        return redirect("order_menu", token=token)

    subtotal = sum(
        (Decimal(line["unit_price"]) * line["quantity"]) for line in cart.values()
    )
    settings = getattr(table.restaurant, "settings", None)
    tax = (subtotal * settings.tax_pct / 100) if settings else Decimal("0")
    service = (subtotal * settings.service_charge_pct / 100) if settings else Decimal("0")
    total = subtotal + tax + service

    # Digital payment methods zilizowekwa tayari
    from .models import PaymentProviderConfig
    enabled_digital = list(
        PaymentProviderConfig.objects.filter(
            restaurant=table.restaurant, enabled=True,
        ).exclude(method="CASH").values_list("method", flat=True)
    )
    # Always provide display names kwa methods zilizoruhusiwa
    DIGITAL_DISPLAY = {
        "M_PESA": "M-Pesa",
        "AIRTEL": "Airtel Money",
        "MIXX": "Mixx by Yas",
        "HALOPESA": "HaloPesa",
        "CARD": "Kadi ya Benki",
    }
    digital_methods = [
        {"code": code, "name": DIGITAL_DISPLAY.get(code, code)}
        for code in enabled_digital if code in DIGITAL_DISPLAY
    ]

    return render(request, "core/order_cart.html", {
        "restaurant": table.restaurant,
        "table": table,
        "cart": cart,
        "subtotal": subtotal,
        "tax": tax,
        "service": service,
        "total": total,
        "lang": lang,
        "digital_methods": digital_methods,
    })


def order_checkout(request, token):
    table = _get_table_by_token(token)
    if not table or request.method != "POST":
        return redirect("order_menu", token=token)

    cart = request.session.get(f"cart_{token}", {})
    if not cart:
        messages.warning(request, "Cart yako ni tupu.")
        return redirect("order_menu", token=token)

    payment_choice = request.POST.get("payment_choice", "PAY_LATER")
    payment_method = request.POST.get("payment_method", "CASH")

    customer_name = (request.POST.get("customer_name") or "").strip()[:120]
    customer_phone = (request.POST.get("customer_phone") or "").strip()[:20]

    # Validation
    if payment_choice == "PAY_NOW" and payment_method == "CASH":
        payment_method = "CASH"  # force cash to pay_later
        payment_choice = "PAY_LATER"

    if payment_choice == "PAY_NOW" and not customer_phone:
        messages.error(request, "Kwa malipo ya simu, namba ya simu inahitajika.")
        return redirect("order_cart", token=token)

    restaurant = table.restaurant
    settings = getattr(restaurant, "settings", None)
    customer_session = _get_or_create_customer_session(request, table, token)

    with transaction.atomic():
        # Re-validate prices
        subtotal = Decimal("0")
        lines = []
        for line in cart.values():
            item = MenuItem.objects.get(
                id=line["item_id"], restaurant=restaurant,
                availability="AVAILABLE", active=True,
            )
            variant = None
            if line.get("variant_id"):
                variant = MenuItemVariant.objects.get(id=line["variant_id"])
            unit_price = item.price + (variant.price_delta if variant else Decimal("0"))
            line_total = unit_price * line["quantity"]
            subtotal += line_total
            lines.append({
                "item": item, "variant": variant,
                "name": item.name_en,
                "unit_price": unit_price,
                "quantity": line["quantity"],
                "line_total": line_total,
                "notes": line["notes"],
            })

        tax = (subtotal * settings.tax_pct / 100) if settings else Decimal("0")
        service = (subtotal * settings.service_charge_pct / 100) if settings else Decimal("0")
        total = subtotal + tax + service

        order = Order.objects.create(
            order_number=Order.next_order_number(restaurant),
            restaurant=restaurant, table=table,
            session=customer_session.dining_session,
            customer_session=customer_session,
            customer_name=customer_name, customer_phone=customer_phone,
            type="DINE_IN", status="SUBMITTED", payment_status="PENDING",
            subtotal=subtotal, tax_amount=tax, service_charge=service,
            total_amount=total,
        )
        for l in lines:
            OrderItem.objects.create(
                order=order, item=l["item"], variant=l["variant"],
                name_snapshot=l["name"], unit_price=l["unit_price"],
                quantity=l["quantity"], line_total=l["line_total"],
                notes=l["notes"],
            )
        OrderStatusHistory.objects.create(
            order=order, to_status="SUBMITTED", changed_by="CUSTOMER",
        )
        table.status = "OCCUPIED"
        table.save()

    # ── PAY NOW: jaribu kuanzisha payment kwa adapter ──
    if payment_choice == "PAY_NOW" and payment_method != "CASH":
        try:
            from .payments import get_adapter
            adapter = get_adapter(payment_method, restaurant)
            if adapter:
                result = adapter.initiate(order, customer_phone)
                if not result.success:
                    messages.warning(
                        request,
                        f"{result.message} Oda yako imepokelewa – unaweza kulipa cash kwa mhudumu."
                    )
        except Exception as e:
            messages.warning(request, "Malipo ya simu hayajakamilika. Oda yako imepokelewa – unaweza kulipa cash kwa mhudumu.")

    # Clear cart
    request.session[f"cart_{token}"] = {}
    messages.success(request, f"Oda {order.order_number} imepokelewa!")
    return redirect("order_confirmation", order_id=order.id)


# ═══════════════════════════════════════════════════
# CONFIRMATION (with tracking link)
# ═══════════════════════════════════════════════════
def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    try:
        settings_obj = order.restaurant.settings
    except Exception:
        settings_obj = None

    # Tafuta customer_session: kwanza kwenye order, kisha session
    customer_session = getattr(order, "customer_session", None)
    if not customer_session and order.session:
        customer_session = order.session.customer_sessions.first()

    return render(request, "core/order_confirmation.html", {
        "order": order,
        "customer_session": customer_session,
        "promo_enabled": True,
        "promo_heading": getattr(settings_obj, "promo_heading", None) or "MORE ORDERS. MORE REWARDS!",
        "promo_message": getattr(settings_obj, "promo_message", None) or "Install our app today and enjoy exclusive rewards every time you visit us.",
    })


def _get_loyalty(customer_session):
    try:
        from .models import LoyaltyAccount
        for o in customer_session.orders.all():
            if o.customer_phone:
                return LoyaltyAccount.objects.filter(
                    restaurant=customer_session.table.restaurant,
                    phone_number=o.customer_phone,
                ).first()
    except Exception:
        pass
    return None

def order_track(request, session_token):
    customer_session = get_object_or_404(
        CustomerSession, token=session_token,
        status__in=["ACTIVE", "CLOSED"],
    )
    orders = customer_session.orders.select_related("table").prefetch_related(
        "items", "status_history"
    ).order_by("-created_at")

    total_spent = sum(
        (o.total_amount for o in orders if o.payment_status == "PAID"),
        Decimal("0"),
    )

    return render(request, "core/order_track.html", {
        "customer_session": customer_session,
        "restaurant": customer_session.table.restaurant,
        "table": customer_session.table,
        "orders": orders,
        "total_spent": total_spent,
        "loyalty": _get_loyalty(customer_session),
    })


# ═══════════════════════════════════════════════════
# CLOSE TABLE (staff only – closes all customer sessions)
# ═══════════════════════════════════════════════════
def close_table(request, table_id):
    from django.contrib.auth.decorators import login_required
    # This view must be wrapped by login_required in urls
    return _close_table_impl(request, table_id)


def _close_table_impl(request, table_id):
    from .views import _user_restaurant, _role_required
    if not request.user.is_authenticated:
        return redirect("login")

    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return HttpResponseForbidden("Huna restaurant.")
    if not _role_required(request.user, ["OWNER", "MANAGER", "WAITER", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    from .models import RestaurantTable
    from .audit import log_action

    table = get_object_or_404(RestaurantTable, id=table_id, restaurant=restaurant)

    if request.method == "POST":
        with transaction.atomic():
            now = timezone.now()
            # Close all active customer sessions
            CustomerSession.objects.filter(
                table=table, status="ACTIVE"
            ).update(status="CLOSED", closed_at=now)
            # Close dining sessions
            DiningSession.objects.filter(
                table=table, status="OPEN"
            ).update(status="CLOSED", closed_at=now)
            # Free table
            table.status = "AWAITING_CLEANING"
            table.save()

        log_action(request.user, restaurant, "UPDATE", "Table",
                   entity_id=table.id, details=f"Meza {table.label} imefungwa", request=request)
        messages.success(request, f"Meza {table.label} imefungwa. Wateja wa zamani hawawezi kuagiza tena.")

    return redirect(request.META.get("HTTP_REFERER", "/waiter/"))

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

