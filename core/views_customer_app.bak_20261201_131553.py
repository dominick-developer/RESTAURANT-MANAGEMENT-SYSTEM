"""Customer app views (no auth required — session-based)."""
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

from django.core.paginator import Paginator
from django.core.exceptions import FieldError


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

    from datetime import datetime
    from django.db.models import Count, Sum
    from .models import OrderItem, LoyaltyAccount, MenuItem

    hour = datetime.now().hour
    if hour < 12:
        greeting = "Habari za asubuhi"
    elif hour < 17:
        greeting = "Habari za mchana"
    else:
        greeting = "Habari za jioni"

    restaurants_qs = Restaurant.objects.filter(status="ACTIVE").select_related("settings").order_by("name")
    restaurants = list(restaurants_qs[:20])

    # Serialize restaurant GPS + delivery info kwa JS
    restaurants_geo = []
    for r in restaurants:
        s = getattr(r, "settings", None)
        restaurants_geo.append({
            "id": str(r.id),
            "name": r.name,
            "lat": float(r.latitude) if r.latitude else None,
            "lng": float(r.longitude) if r.longitude else None,
            "delivery_enabled": bool(s and s.delivery_enabled),
            "radius_km": float(s.delivery_radius_km) if s and s.delivery_radius_km else 0,
            "delivery_fee": float(s.delivery_fee) if s else 0,
            "url": f"/app/r/{r.id}/",
        })

    featured_items = MenuItem.objects.filter(
        restaurant__status="ACTIVE",
        active=True,
        availability="AVAILABLE",
        image__isnull=False,
    ).select_related("restaurant", "category").order_by("-id")[:8]

    active_order = None
    active_order_progress = 0
    recent_orders = Order.objects.none()
    orders = Order.objects.none()
    favorite_items = []
    loyalty = None
    loyalty_next_at = 100
    loyalty_progress_pct = 0
    points_remaining = 0
    total_spent = 0
    active_count = 0
    unread_notifications = 0
    referral_code = f"MDS-{(pref.phone or '0000')[:4]}"

    if pref.phone:
        all_orders = Order.objects.filter(
            customer_phone=pref.phone
        ).select_related("restaurant")

        STATUS_PROGRESS = {
            "SUBMITTED": 15, "ACCEPTED": 30, "PREPARING": 55,
            "READY": 80, "SERVED": 95, "COMPLETED": 100,
        }

        active_order = all_orders.exclude(
            status__in=["COMPLETED", "CANCELLED", "SERVED"]
        ).order_by("-created_at").first()

        if active_order:
            active_order_progress = STATUS_PROGRESS.get(active_order.status, 0)

        active_count = all_orders.exclude(
            status__in=["COMPLETED", "CANCELLED"]
        ).count()

        orders = all_orders.order_by("-created_at")[:15]
        recent_orders = all_orders.filter(status="COMPLETED").order_by("-created_at")[:3]

        favorite_items = list(
            OrderItem.objects
            .filter(order__customer_phone=pref.phone, item__isnull=False)
            .values("item__id", "item__name_en", "item__image", "item__price")
            .annotate(count=Count("id"))
            .order_by("-count")[:4]
        )

        loyalty = LoyaltyAccount.objects.filter(phone_number=pref.phone).first()

        last_order = all_orders.order_by("-created_at").first()
        if last_order:
            try:
                loyalty_next_at = last_order.restaurant.settings.loyalty_min_points_for_reward or 100
            except Exception:
                pass

        if loyalty and loyalty_next_at > 0:
            loyalty_progress_pct = min(100, int((loyalty.points_balance / loyalty_next_at) * 100))
            points_remaining = max(0, loyalty_next_at - loyalty.points_balance)

        total_spent = all_orders.filter(payment_status="PAID").aggregate(
            s=Sum("total_amount")
        )["s"] or 0

    return render(request, "core/customer_app/dashboard.html", {
        "preference": pref,
        "greeting": greeting,
        "referral_code": referral_code,
        "restaurants": restaurants,
        "featured_items": featured_items,
        "orders": orders,
        "active_order": active_order,
        "active_order_progress": active_order_progress,
        "active_count": active_count,
        "recent_orders": recent_orders,
        "favorite_items": favorite_items,
        "loyalty": loyalty,
        "loyalty_next_at": loyalty_next_at,
        "loyalty_progress_pct": loyalty_progress_pct,
        "points_remaining": points_remaining,
        "total_spent": total_spent,
        "unread_notifications": unread_notifications,
        "restaurants_geo": restaurants_geo,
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

@require_http_methods(["POST"])
def reorder(request, order_id):
    """Rudia oda - ongeza items zote kwenye cart."""
    pref = _get_preference(request)
    if not pref:
        return redirect("customer_app:app_home")

    original = get_object_or_404(Order, id=order_id)
    restaurant = original.restaurant
    cart_key = f"cart_app_{restaurant.id}"
    cart = request.session.get(cart_key, {})
    if not isinstance(cart, dict):
        cart = {}

    added = 0
    for order_item in original.items.all():
        item = order_item.item
        if not item or not item.active or item.availability != "AVAILABLE":
            continue
        line_key = str(item.id)
        if line_key in cart:
            cart[line_key]["quantity"] += order_item.quantity
        else:
            cart[line_key] = {
                "item_id": str(item.id),
                "name": item.name_en,
                "unit_price": str(item.price),
                "quantity": order_item.quantity,
            }
        added += 1

    request.session[cart_key] = cart
    if added > 0:
        messages.success(request, f"Vyakula {added} vimeongezwa kwenye cart.")
    else:
        messages.warning(request, "Hakuna vyakula vilivyopatikana sasa.")
    return redirect("customer_app:preorder_cart", restaurant_id=restaurant.id)

# ═══════════════════════════════════════════════════════════════
# PLACEHOLDER PAGES (Awamu zijazo)
# ═══════════════════════════════════════════════════════════════

def _placeholder(request, title, description, icon="🚧"):
    pref = _get_preference(request)
    return render(request, "core/customer_app/placeholder.html", {
        "preference": pref,
        "title": title,
        "description": description,
        "icon": icon,
    })


def scan_qr(request):
    """Ukurasa wa kusoma QR code ya meza (camera + manual entry)."""
    pref = _get_preference(request)
    return render(request, "core/customer_app/scan_qr.html", {
        "preference": pref,
    })


def scan_qr_process(request):
    """Inapokea token ya QR (POST) na kumpeleka mteja kwenye menu ya meza."""
    from .models import TableQrToken

    if request.method != "POST":
        return redirect("customer_app:scan_qr")

    token = (request.POST.get("token") or "").strip()
    if not token:
        messages.error(request, "QR code tupu. Jaribu tena.")
        return redirect("customer_app:scan_qr")

    if token.startswith("http://") or token.startswith("https://"):
        return redirect(token)

    try:
        qr = TableQrToken.objects.get(token=token, active=True)
    except TableQrToken.DoesNotExist:
        messages.error(request, "QR code si sahihi au imepitwa na muda.")
        return redirect("customer_app:scan_qr")

    return redirect("order_menu", token=qr.token)

def delivery_browse(request):
    return _placeholder(request, "Order Delivery", "Kipengele hiki kinakuja hivi karibuni. Tutakuwezesha kuagiza chakula ukiwa nyumbani.", "🛵")

def explore(request):
    return _placeholder(request, "Gundua Migahawa", "Orodha kamili ya migahawa inakuja hivi karibuni.", "🔍")

def my_orders(request):
    """Ukurasa kamili wa oda zote za mteja, na filters + pagination."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    all_orders = Order.objects.none()
    if pref.phone:
        all_orders = Order.objects.filter(
            customer_phone=pref.phone
        ).select_related("restaurant").prefetch_related("items").order_by("-created_at")

    status_filter = (request.GET.get("status") or "all").lower()
    qs = all_orders
    if status_filter == "active":
        qs = qs.exclude(status__in=["COMPLETED", "CANCELLED", "SERVED"])
    elif status_filter == "completed":
        qs = qs.filter(status__in=["COMPLETED", "SERVED"])
    elif status_filter == "cancelled":
        qs = qs.filter(status="CANCELLED")

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    counts = {
        "all": all_orders.count(),
        "active": all_orders.exclude(status__in=["COMPLETED", "CANCELLED", "SERVED"]).count(),
        "completed": all_orders.filter(status__in=["COMPLETED", "SERVED"]).count(),
        "cancelled": all_orders.filter(status="CANCELLED").count(),
    }

    hour = datetime.now().hour
    if hour < 12:
        greeting = "Habari za asubuhi"
    elif hour < 17:
        greeting = "Habari za mchana"
    else:
        greeting = "Habari za jioni"

    return render(request, "core/customer_app/my_orders.html", {
        "preference": pref,
        "page_obj": page_obj,
        "status_filter": status_filter,
        "counts": counts,
        "greeting": greeting,
        "active_count": counts["active"],
    })

def favorites(request):
    return _placeholder(request, "Vipendwa", "Vyakula na migahawa unayopenda vinakuja hivi karibuni.", "❤️")

def rewards(request):
    return _placeholder(request, "Rewards", "Rewards kamili na promotions zinakuja hivi karibuni.", "🎁")

def support(request):
    return _placeholder(request, "Msaada", "Tuma complaints, ripoti matatizo, au uliza maswali. Inakuja hivi karibuni.", "💬")
