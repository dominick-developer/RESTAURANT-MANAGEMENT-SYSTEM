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
from datetime import timedelta
import math


def _get_or_create_session(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def _sync_preference_from_account(request):
    """Copy CustomerAccount → CustomerPreference (session), kama mteja ameingia."""
    from .models import CustomerAccount
    if not request.user.is_authenticated or not isinstance(request.user, CustomerAccount):
        return None

    sk = _get_or_create_session(request)
    pref, _ = CustomerPreference.objects.update_or_create(
        session_key=sk,
        defaults={
            "full_name": request.user.full_name,
            "phone": request.user.phone or "",
            "language": request.user.language or "sw",
        },
    )
    return pref


def _get_preference(request):
    """Priority: logged-in account → session preference."""
    from .models import CustomerAccount
    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        return _sync_preference_from_account(request)

    sk = _get_or_create_session(request)
    return CustomerPreference.objects.filter(session_key=sk).first()


def _haversine_km(lat1, lon1, lat2, lon2):
    """Umbali kati ya pointi 2 (km)."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return R * 2 * math.asin(math.sqrt(a))



# ═══════════════════════════════════════════════════════════════
# ONBOARDING
# ═══════════════════════════════════════════════════════════════

def app_home(request):
    """Smart entry point:
    - Logged-in customer → dashboard (PWA reopen case).
    - Guest → onboarding wizard.
    """
    from .models import CustomerAccount

    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        _sync_preference_from_account(request)
        return redirect("customer_app:dashboard")

    pref = _get_preference(request)
    return render(request, "core/customer_app/onboarding.html", {
        "is_logged_in": False,
        "form_data": {},
    })



@require_http_methods(["POST"])
def save_onboarding(request):
    """Multi-step onboarding: create CustomerAccount, redirect to LOGIN (not auto-login)."""
    from .models import CustomerAccount
    from django.urls import reverse

    is_logged_in = request.user.is_authenticated and isinstance(request.user, CustomerAccount)

    full_name = request.POST.get("full_name", "").strip()
    phone = request.POST.get("phone", "").strip()
    meal_type = request.POST.get("preferred_meal_type", "LUNCH")
    eat_time = request.POST.get("preferred_eat_time") or None
    language = request.POST.get("language", "sw")
    next_url = request.POST.get("next", "").strip()

    errors = []
    error_step = 1

    if not full_name:
        errors.append("Jina kamili linahitajika.")

    username = ""
    password = ""
    if not is_logged_in:
        username = request.POST.get("username", "").strip().lower()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        if not username:
            errors.append("Jina la kuingia linahitajika.")
            error_step = 3
        elif len(username) < 3:
            errors.append("Jina la kuingia liwe angalau herufi 3.")
            error_step = 3
        elif not all(ch.isalnum() or ch in "._" for ch in username):
            errors.append("Jina la kuingia litumie herufi, namba, dot au underscore tu.")
            error_step = 3
        elif CustomerAccount.objects.filter(username=username).exists():
            errors.append("Jina la kuingia tayari linatumika. Chagua lingine.")
            error_step = 3

        if not password:
            errors.append("Neno la siri linahitajika.")
            error_step = 4
        elif len(password) < 8:
            errors.append("Neno la siri liwe angalau herufi 8.")
            error_step = 4
        elif password != password2:
            errors.append("Maneno ya siri hayafanani.")
            error_step = 4

        if phone and CustomerAccount.objects.filter(phone=phone).exists():
            errors.append("Namba hii ya simu tayari inatumika.")
            error_step = 2

    if errors:
        for e in errors:
            messages.error(request, e)
        return render(request, "core/customer_app/onboarding.html", {
            "is_logged_in": is_logged_in,
            "form_data": request.POST,
            "error_step": error_step,
            "show_errors": True,
        })

    # ── Create or update account ──
    try:
        if is_logged_in:
            acc = request.user
            acc.full_name = full_name or acc.full_name
            if phone:
                acc.phone = phone
            acc.language = language
            acc.save()
        else:
            acc = CustomerAccount.objects.create(
                username=username,
                full_name=full_name,
                phone=phone or None,
                is_active=True,
            )
            acc.set_password(password)
            acc.save()
    except Exception as e:
        messages.error(request, f"Hitilafu: {str(e)}")
        return render(request, "core/customer_app/onboarding.html", {
            "is_logged_in": is_logged_in,
            "form_data": request.POST,
            "error_step": 1,
        })

    # ── Save preferences ──
    sk = _get_or_create_session(request)
    CustomerPreference.objects.update_or_create(
        session_key=sk,
        defaults={
            "full_name": full_name,
            "phone": phone,
            "preferred_meal_type": meal_type,
            "preferred_eat_time": eat_time,
            "language": language,
        },
    )

    # ── DO NOT auto-login. Redirect to login page. ──
    if is_logged_in:
        messages.success(request, "Wasifu wako umeshahifadhiwa. Karibu!")
        return redirect("customer_app:dashboard")

    messages.success(
        request,
        f"Akaunti yako imeundwa! Ingia kwa username «{username}» au simu {phone or ''}.",
    )

    # Build login URL with `next` (respects checkout target)
    login_url = reverse("customer_login")
    if next_url and next_url.startswith("/"):
        return redirect(f"{login_url}?next={next_url}")
    return redirect(f"{login_url}?next=/app/dashboard/")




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

    # Credibility badges kwa kila restaurant
    from .models import RestaurantCredibility
    credibility_map = {
        c.restaurant_id: c
        for c in RestaurantCredibility.objects.filter(
            restaurant__in=restaurants
        ).select_related("restaurant")
    }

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
        "credibility_map": credibility_map,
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

    from .models import CustomerAccount
    is_logged_in = request.user.is_authenticated and isinstance(request.user, CustomerAccount)

    return render(request, "core/customer_app/preorder_cart.html", {
        "preference": pref,
        "restaurant": restaurant,
        "cart": cart,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "is_logged_in": is_logged_in,
    })


@require_http_methods(["POST"])
def preorder_checkout(request, restaurant_id):
    from .models import CustomerAccount
    from django.urls import reverse

    # ── STEP 1: Require login (CustomerAccount) ──
    if not request.user.is_authenticated or not isinstance(request.user, CustomerAccount):
        messages.info(request, "Tafadhali jisajili au ingia ili kuweka oda yako.")
        next_url = reverse("customer_app:preorder_cart", kwargs={"restaurant_id": restaurant_id})
        return redirect(f"/app/onboarding/?next={next_url}")

    pref = _get_preference(request)
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    cart_key = f"cart_app_{restaurant_id}"
    cart = request.session.get(cart_key, {})

    if not cart:
        messages.warning(request, "Cart yako ni tupu.")
        return redirect("customer_app:preorder_menu", restaurant_id=restaurant_id)

    # ── STEP 2: Parse schedule ──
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

    # ── STEP 3: Build order lines ──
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

        # ── STEP 4: Customer name/phone from ACCOUNT (not preference) ──
        customer_name = request.user.full_name or (pref.full_name if pref else "Mteja")
        customer_phone = request.user.phone or (pref.phone if pref else "")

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
            customer_name=customer_name,
            customer_phone=customer_phone,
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
    """Legacy alias — inaelekeza kwenye Order Now choice page."""
    return redirect("customer_app:order_now")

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

def settings_page(request):
    """Settings — ratiba ya kula, budget, account."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    if request.method == "POST":
        form_type = request.POST.get("form_type")

        if form_type == "schedule":
            pref.preferred_meal_type = request.POST.get("preferred_meal_type", "LUNCH")
            pref.preferred_eat_time = request.POST.get("preferred_eat_time") or None
            try:
                pref.daily_budget = Decimal(request.POST.get("daily_budget") or "0")
            except Exception:
                pref.daily_budget = Decimal("0")
            pref.save()
            messages.success(request, "✅ Ratiba ya kula imehifadhiwa!")

        elif form_type == "account":
            pref.full_name = request.POST.get("full_name", "").strip()
            pref.phone = request.POST.get("phone", "").strip()
            pref.language = request.POST.get("language", "sw")
            pref.save()
            messages.success(request, "✅ Akaunti imebadilishwa!")

        return redirect("customer_app:settings")

    hour = datetime.now().hour
    greeting = "Habari za asubuhi" if hour < 12 else ("Habari za mchana" if hour < 17 else "Habari za jioni")

    return render(request, "core/customer_app/settings.html", {
        "preference": pref, "greeting": greeting,
    })

# ═══════════════════════════════════════════════════════════════
# ORDER NOW — Queue vs Delivery flow
# ═══════════════════════════════════════════════════════════════

def order_now_start(request):
    """Ukurasa wa kuchagua: Wahi Foleni au Delivery."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")
    return render(request, "core/customer_app/order_now_choice.html", {"preference": pref})


def queue_pick_restaurant(request):
    """Orodha ya migahawa ya kuchagua kwa GPS filter."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurants = list(Restaurant.objects.filter(status="ACTIVE").select_related("settings").order_by("name")[:30])
    restaurants_geo = []
    for r in restaurants:
        s = getattr(r, "settings", None)
        restaurants_geo.append({
            "id": str(r.id), "name": r.name,
            "lat": float(r.latitude) if r.latitude else None,
            "lng": float(r.longitude) if r.longitude else None,
        })

    return render(request, "core/customer_app/queue_pick_restaurant.html", {
        "preference": pref,
        "restaurants": restaurants,
        "restaurants_geo": restaurants_geo,
    })


@require_http_methods(["POST"])
def queue_join(request, restaurant_id):
    """Mteja anajiunga foleni — hold 15 min + points."""
    from .models import QueueTicket, LoyaltyAccount, LoyaltyTransaction

    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurant = get_object_or_404(Restaurant, id=restaurant_id, status="ACTIVE")

    # Cancel old tickets kwa session hii
    if request.session.session_key:
        QueueTicket.objects.filter(
            customer_session=request.session.session_key, status="HOLDING"
        ).update(status="CANCELLED")

    phone = (request.POST.get("phone") or pref.phone or "").strip()
    if not phone:
        messages.error(request, "Tafadhali weka namba yako ya simu.")
        return redirect("customer_app:queue_pick")

    # Award points
    settings_obj = getattr(restaurant, "settings", None)
    points_awarded = 0
    if pref.phone and settings_obj and settings_obj.points_per_queue_join > 0:
        account, _ = LoyaltyAccount.objects.get_or_create(
            restaurant=restaurant, phone_number=pref.phone,
            defaults={"points_balance": 0},
        )
        account.points_balance += settings_obj.points_per_queue_join
        account.save(update_fields=["points_balance"])
        LoyaltyTransaction.objects.create(
            account=account, points=settings_obj.points_per_queue_join,
            transaction_type="EARN",
            description=f"Foleni {restaurant.name}",
        )
        points_awarded = settings_obj.points_per_queue_join

    ticket = QueueTicket.objects.create(
        restaurant=restaurant,
        phone=phone,
        customer_name=pref.full_name,
        status="HOLDING",
        expires_at=timezone.now() + timedelta(minutes=15),
        customer_session=request.session.session_key or "",
        points_awarded=points_awarded,
    )
    return redirect("customer_app:queue_status", ticket_id=ticket.id)


def queue_status(request, ticket_id):
    """Ukurasa wa countdown — dakika 15."""
    from .models import QueueTicket
    ticket = get_object_or_404(QueueTicket, id=ticket_id)

    # Check expiry on access
    if ticket.status == "HOLDING" and ticket.expires_at < timezone.now():
        ticket.status = "EXPIRED"
        ticket.save(update_fields=["status"])

    pref = _get_preference(request)
    return render(request, "core/customer_app/queue_hold.html", {
        "ticket": ticket, "preference": pref,
        "seconds_remaining": ticket.seconds_remaining,
    })


@require_http_methods(["POST"])
def queue_cancel(request, ticket_id):
    from .models import QueueTicket
    ticket = get_object_or_404(QueueTicket, id=ticket_id)
    if ticket.status == "HOLDING":
        ticket.status = "CANCELLED"
        ticket.save(update_fields=["status"])
        messages.info(request, "Nafasi yako imeachwa.")
    return redirect("customer_app:dashboard")


# ═══════════════════════════════════════════════════════════════
# DELIVERY
# ═══════════════════════════════════════════════════════════════

def delivery_setup(request):
    """Form ya delivery — chagua mgahawa + eneo + GPS."""
    from .models import ServiceArea

    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurants = list(Restaurant.objects.filter(status="ACTIVE").select_related("settings").order_by("name")[:30])
    restaurants_geo = []
    for r in restaurants:
        s = getattr(r, "settings", None)
        restaurants_geo.append({
            "id": str(r.id), "name": r.name,
            "lat": float(r.latitude) if r.latitude else None,
            "lng": float(r.longitude) if r.longitude else None,
            "delivery_enabled": bool(s and s.delivery_enabled),
            "radius_km": float(s.delivery_radius_km) if s else 0,
            "delivery_fee": float(s.delivery_fee) if s else 0,
        })

    areas = list(ServiceArea.objects.filter(active=True).order_by("name"))
    areas_geo = [{
        "id": str(a.id), "name": a.name,
        "lat": float(a.latitude), "lng": float(a.longitude),
        "radius_km": float(a.radius_km),
    } for a in areas]

    return render(request, "core/customer_app/delivery_setup.html", {
        "preference": pref,
        "restaurants": restaurants,
        "restaurants_geo": restaurants_geo,
        "areas": areas,
        "areas_geo": areas_geo,
    })


@require_http_methods(["POST"])
def delivery_confirm(request):
    """Inaunda DeliveryRequest — inathibitisha GPS ni ndani ya eneo."""
    from .models import DeliveryRequest, ServiceArea, LoyaltyAccount, LoyaltyTransaction

    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    try:
        restaurant_id = request.POST.get("restaurant_id")
        restaurant = Restaurant.objects.get(id=restaurant_id, status="ACTIVE")
    except Exception:
        messages.error(request, "Mgahawa si sahihi.")
        return redirect("customer_app:delivery_setup")

    phone = (request.POST.get("phone") or "").strip()
    address = (request.POST.get("address") or "").strip()
    lat_raw = request.POST.get("lat")
    lng_raw = request.POST.get("lng")

    if not (phone and address and lat_raw and lng_raw):
        messages.error(request, "Jaza sehemu zote (simu, anwani, na ruhusu GPS).")
        return redirect("customer_app:delivery_setup")

    try:
        lat = float(lat_raw)
        lng = float(lng_raw)
    except Exception:
        messages.error(request, "GPS si sahihi.")
        return redirect("customer_app:delivery_setup")

    # Validate — location iko ndani ya ServiceArea yoyote?
    matched_area = None
    for area in ServiceArea.objects.filter(active=True):
        d = _haversine_km(lat, lng, float(area.latitude), float(area.longitude))
        if d <= float(area.radius_km):
            matched_area = area
            break

    if not matched_area:
        messages.error(request, "Eneo lako halijulikani. Chagua eneo maarufu (Mikocheni, Masaki, Kariakoo...).")
        return redirect("customer_app:delivery_setup")

    # Award points
    settings_obj = getattr(restaurant, "settings", None)
    points_awarded = 0
    if pref.phone and settings_obj and settings_obj.points_per_delivery > 0:
        account, _ = LoyaltyAccount.objects.get_or_create(
            restaurant=restaurant, phone_number=pref.phone,
            defaults={"points_balance": 0},
        )
        account.points_balance += settings_obj.points_per_delivery
        account.save(update_fields=["points_balance"])
        LoyaltyTransaction.objects.create(
            account=account, points=settings_obj.points_per_delivery,
            transaction_type="EARN",
            description=f"Delivery {restaurant.name}",
        )
        points_awarded = settings_obj.points_per_delivery

    dr = DeliveryRequest.objects.create(
        restaurant=restaurant, phone=phone, customer_name=pref.full_name,
        address_text=address, latitude=lat, longitude=lng,
        service_area=matched_area, status="PENDING",
        expires_at=timezone.now() + timedelta(minutes=15),
        customer_session=request.session.session_key or "",
        points_awarded=points_awarded,
    )

    # Store delivery mode kwenye session ya restaurant
    request.session[f"delivery_id_{restaurant.id}"] = str(dr.id)
    messages.success(
        request,
        f"✅ Delivery imeandaliwa kwa {matched_area.name}! +{points_awarded} points 🎁"
    )
    return redirect("customer_app:preorder_menu", restaurant_id=restaurant.id)


# ═══════════════════════════════════════════════════════════════
# REWARDS + EXPLORE
# ═══════════════════════════════════════════════════════════════

def rewards(request):
    """Ukurasa kamili wa rewards — points, history, redemption."""
    from .models import LoyaltyAccount, LoyaltyTransaction, RestaurantSettings

    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    accounts = []
    total_points = 0
    transactions = []
    min_pts = 1000
    reward_val = 5000

    if pref.phone:
        accounts = list(LoyaltyAccount.objects.filter(phone_number=pref.phone).select_related("restaurant"))
        total_points = sum(a.points_balance for a in accounts)
        for a in accounts:
            transactions.extend(LoyaltyTransaction.objects.filter(account=a).order_by("-created_at")[:10])
        transactions = sorted(transactions, key=lambda t: t.created_at, reverse=True)[:20]

        if accounts:
            first_s = getattr(accounts[0].restaurant, "settings", None)
            if first_s:
                min_pts = first_s.loyalty_min_points_for_reward
                reward_val = first_s.loyalty_reward_value_tzs

    return render(request, "core/customer_app/rewards.html", {
        "preference": pref,
        "accounts": accounts,
        "total_points": total_points,
        "transactions": transactions,
        "min_pts": min_pts,
        "reward_val": reward_val,
        "can_redeem": total_points >= min_pts,
    })


def explore(request):
    """Gundua — orodha ya migahawa + button ya Scan QR."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurants = list(Restaurant.objects.filter(status="ACTIVE").select_related("settings").order_by("name")[:30])
    restaurants_geo = []
    for r in restaurants:
        s = getattr(r, "settings", None)
        restaurants_geo.append({
            "id": str(r.id), "name": r.name,
            "lat": float(r.latitude) if r.latitude else None,
            "lng": float(r.longitude) if r.longitude else None,
            "delivery_enabled": bool(s and s.delivery_enabled),
            "radius_km": float(s.delivery_radius_km) if s else 0,
            "delivery_fee": float(s.delivery_fee) if s else 0,
        })

    return render(request, "core/customer_app/explore.html", {
        "preference": pref,
        "restaurants": restaurants,
        "restaurants_geo": restaurants_geo,
    })

def my_location(request):
    """Ukurasa wa kuweka mahali pa mteja (GPS au address)."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    if request.method == "POST":
        address = (request.POST.get("saved_address") or "").strip()
        lat_raw = request.POST.get("lat")
        lng_raw = request.POST.get("lng")

        pref.saved_address = address

        if lat_raw and lng_raw:
            try:
                pref.saved_latitude = Decimal(lat_raw)
                pref.saved_longitude = Decimal(lng_raw)
            except Exception:
                pass
        else:
            # Kama hana GPS, acha zilizopo
            pass

        pref.save()
        messages.success(request, "✅ Mahali pako pamehifadhiwa!")
        return redirect("customer_app:my_location")

    hour = datetime.now().hour
    greeting = "Habari za asubuhi" if hour < 12 else ("Habari za mchana" if hour < 17 else "Habari za jioni")

    return render(request, "core/customer_app/my_location.html", {
        "preference": pref,
        "greeting": greeting,
    })
