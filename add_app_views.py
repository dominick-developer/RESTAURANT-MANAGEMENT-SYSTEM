from pathlib import Path

Path("core/views_customer_app.py").write_text('''"""Customer app views (no auth required — session-based)."""
from decimal import Decimal
from datetime import datetime

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .models import (
    Restaurant, MenuItem, Order, OrderItem, OrderStatusHistory, CustomerPreference,
)


def _get_or_create_session(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def _get_preference(request):
    sk = _get_or_create_session(request)
    return CustomerPreference.objects.filter(session_key=sk).first()


# ═══════════════════════════════════════════════════════════════
# ONBOARDING
# ═══════════════════════════════════════════════════════════════

def app_home(request):
    """Kama hana preference → onboarding. Kama ana → dashboard."""
    pref = _get_preference(request)
    if pref and pref.full_name:
        return redirect("customer_app:dashboard")
    return render(request, "core/customer_app/onboarding.html")


@require_http_methods(["POST"])
def save_onboarding(request):
    sk = _get_or_create_session(request)
    CustomerPreference.objects.update_or_create(
        session_key=sk,
        defaults={
            "full_name": request.POST.get("full_name", "").strip(),
            "phone": request.POST.get("phone", "").strip(),
            "preferred_meal_type": request.POST.get("preferred_meal_type", "LUNCH"),
            "preferred_eat_time": request.POST.get("preferred_eat_time") or None,
            "language": request.POST.get("language", "sw"),
        },
    )
    messages.success(request, "Karibu! Tumeandaa kila kitu kwa ajili yako.")
    return redirect("customer_app:dashboard")


# ═══════════════════════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════════════════════

def dashboard(request):
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurants = Restaurant.objects.filter(status="ACTIVE").order_by("name")[:30]

    # Orders za mteja (kwa phone au kwa session ya muda mfupi)
    orders = Order.objects.none()
    if pref.phone:
        orders = Order.objects.filter(
            customer_phone=pref.phone
        ).select_related("restaurant").order_by("-created_at")[:10]

    return render(request, "core/customer_app/dashboard.html", {
        "preference": pref,
        "restaurants": restaurants,
        "orders": orders,
    })


# ═══════════════════════════════════════════════════════════════
# PRE-ORDER (chakula bila QR — kwa app)
# ═══════════════════════════════════════════════════════════════

def preorder_menu(request, restaurant_id):
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurant = get_object_or_404(Restaurant, id=restaurant_id, status="ACTIVE")
    categories = restaurant.categories.prefetch_related("items__variants").filter(
        items__active=True, items__availability="AVAILABLE"
    ).distinct()

    cart_key = f"cart_app_{restaurant_id}"
    cart = request.session.get(cart_key, {})
    if not isinstance(cart, dict):
        cart = {}

    return render(request, "core/customer_app/preorder_menu.html", {
        "preference": pref,
        "restaurant": restaurant,
        "categories": categories,
        "cart": cart,
    })


@require_http_methods(["POST"])
def preorder_add(request, restaurant_id, item_id):
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    item = MenuItem.objects.filter(
        id=item_id, restaurant=restaurant, active=True, availability="AVAILABLE"
    ).first()
    if not item:
        messages.error(request, "Bidhaa haipatikani.")
        return redirect("customer_app:preorder_menu", restaurant_id=restaurant_id)

    quantity = int(request.POST.get("quantity", 1))
    cart_key = f"cart_app_{restaurant_id}"
    cart = request.session.get(cart_key, {})
    if not isinstance(cart, dict):
        cart = {}

    line_key = str(item.id)
    if line_key in cart:
        cart[line_key]["quantity"] += quantity
    else:
        cart[line_key] = {
            "item_id": str(item.id),
            "name": item.name_en,
            "unit_price": str(item.price),
            "quantity": quantity,
        }
    request.session[cart_key] = cart
    messages.success(request, f"{item.name_en} imeongezwa.")
    return redirect("customer_app:preorder_menu", restaurant_id=restaurant_id)


def preorder_cart(request, restaurant_id):
    pref = _get_preference(request)
    if not pref:
        return redirect("customer_app:app_home")

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    cart_key = f"cart_app_{restaurant_id}"
    cart = request.session.get(cart_key, {})

    subtotal = sum(
        (Decimal(v["unit_price"]) * v["quantity"] for v in cart.values()),
        Decimal("0"),
    )
    settings_obj = getattr(restaurant, "settings", None)
    tax = (subtotal * (settings_obj.tax_pct if settings_obj else 0) / 100) if settings_obj else Decimal("0")
    total = subtotal + tax

    return render(request, "core/customer_app/preorder_cart.html", {
        "preference": pref,
        "restaurant": restaurant,
        "cart": cart,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
    })


@require_http_methods(["POST"])
def preorder_checkout(request, restaurant_id):
    pref = _get_preference(request)
    if not pref:
        return redirect("customer_app:app_home")

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    cart_key = f"cart_app_{restaurant_id}"
    cart = request.session.get(cart_key, {})

    if not cart:
        messages.warning(request, "Cart yako ni tupu.")
        return redirect("customer_app:preorder_menu", restaurant_id=restaurant_id)

    # Muda wa kula
    scheduled_for = None
    sched_str = request.POST.get("scheduled_for", "").strip()
    if sched_str:
        try:
            dt = datetime.strptime(sched_str, "%Y-%m-%dT%H:%M")
            scheduled_for = timezone.make_aware(dt)
        except Exception:
            pass

    order_type = request.POST.get("order_type", "TAKEAWAY")
    if order_type not in ("DINE_IN", "TAKEAWAY"):
        order_type = "TAKEAWAY"

    with transaction.atomic():
        subtotal = Decimal("0")
        lines = []
        for line in cart.values():
            item = MenuItem.objects.filter(id=line["item_id"], restaurant=restaurant).first()
            if not item:
                continue
            unit_price = item.price
            line_total = unit_price * line["quantity"]
            subtotal += line_total
            lines.append({
                "item": item,
                "name": line["name"],
                "unit_price": unit_price,
                "quantity": line["quantity"],
                "line_total": line_total,
            })

        if not lines:
            messages.error(request, "Bidhaa hazipatikani sasa.")
            return redirect("customer_app:preorder_menu", restaurant_id=restaurant_id)

        settings_obj = getattr(restaurant, "settings", None)
        tax = (subtotal * (settings_obj.tax_pct if settings_obj else 0) / 100) if settings_obj else Decimal("0")
        total = subtotal + tax

        order = Order.objects.create(
            order_number=Order.next_order_number(restaurant),
            restaurant=restaurant,
            type=order_type,
            status="SUBMITTED",
            payment_status="PENDING",
            subtotal=subtotal,
            tax_amount=tax,
            service_charge=Decimal("0"),
            total_amount=total,
            customer_name=pref.full_name,
            customer_phone=pref.phone,
            scheduled_for=scheduled_for,
            notes=request.POST.get("notes", ""),
        )

        for l in lines:
            OrderItem.objects.create(
                order=order,
                item=l["item"],
                name_snapshot=l["name"],
                unit_price=l["unit_price"],
                quantity=l["quantity"],
                line_total=l["line_total"],
            )

        OrderStatusHistory.objects.create(
            order=order, to_status="SUBMITTED", changed_by="APP_CUSTOMER"
        )

    request.session[cart_key] = {}
    return redirect("customer_app:order_success", order_id=order.id)


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "core/customer_app/order_success.html", {"order": order})
''', encoding="utf-8")
print("[OK] core/views_customer_app.py")
