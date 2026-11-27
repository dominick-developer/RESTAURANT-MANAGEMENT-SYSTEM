import uuid
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView as BaseLoginView
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.db.models import Sum
from django.http import HttpResponseForbidden

from .audit import log_action  # Global import kwa views zote
from .models import (
    TableQrToken, DiningSession, Order, OrderItem,
    OrderStatusHistory, MenuItem, MenuItemVariant, Payment,
)


def _user_restaurant(user):
    if not hasattr(user, "employee"):
        return None
    return user.employee.restaurant


def _role_required(user, allowed_roles):
    return hasattr(user, "employee") and user.employee.role in allowed_roles


@method_decorator(ratelimit(key='ip', rate='5/m', method='POST', block=True), name='post')
class LoginView(BaseLoginView):
    template_name = "core/login.html"

    def get_success_url(self):
        user = self.request.user
        if getattr(user, "is_platform_admin", False):
            return "/platform/"
        return super().get_success_url()


def home(request):
    if not request.user.is_authenticated:
        return redirect("login")
    if getattr(request.user, "is_platform_admin", False):
        return redirect("platform_dashboard")
    return redirect("dashboard")


@login_required
def dashboard(request):
    from django.db.models import Count

    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return HttpResponseForbidden("Huna restaurant.")

    today = timezone.now().date()
    orders_today = Order.objects.filter(restaurant=restaurant, created_at__date=today)
    paid_today = orders_today.filter(payment_status="PAID")

    today_sales = paid_today.aggregate(s=Sum("total_amount"))["s"] or 0
    today_orders = orders_today.count()
    avg_order = (today_sales / today_orders) if today_orders > 0 else 0

    tables_total = restaurant.tables.count()
    tables_occupied = restaurant.tables.filter(status="OCCUPIED").count()

    stats = {
        "today_sales": today_sales,
        "today_orders": today_orders,
        "pending": orders_today.filter(status__in=["SUBMITTED", "PREPARING", "READY"]).count(),
        "completed": orders_today.filter(status="COMPLETED").count(),
        "tables_total": tables_total,
        "tables_occupied": tables_occupied,
        "tables_available": tables_total - tables_occupied,
        "avg_order": avg_order,
    }
    recent_orders = orders_today.select_related("table").order_by("-created_at")[:8]

    top_items = (
        OrderItem.objects.filter(order__in=paid_today)
        .values("name_snapshot")
        .annotate(qty=Sum("quantity"))
        .order_by("-qty")[:5]
    )

    return render(request, "core/dashboard.html", {
        "restaurant": restaurant,
        "stats": stats,
        "recent_orders": recent_orders,
        "top_items": top_items,
    })


@login_required
def waiter_dashboard(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "WAITER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    active_orders = Order.objects.filter(
        restaurant=restaurant,
        status__in=["SUBMITTED", "ACCEPTED", "PREPARING", "READY"],
    ).select_related("table").prefetch_related("items").order_by("created_at")

    return render(request, "core/waiter.html", {
        "restaurant": restaurant, "orders": active_orders,
    })


@login_required
def kds_dashboard(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "CHEF"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    submitted = Order.objects.filter(restaurant=restaurant, status="SUBMITTED").prefetch_related("items")
    preparing = Order.objects.filter(restaurant=restaurant, status="PREPARING").prefetch_related("items")
    ready = Order.objects.filter(restaurant=restaurant, status="READY").prefetch_related("items")

    return render(request, "core/kds.html", {
        "restaurant": restaurant, "submitted": submitted, "preparing": preparing, "ready": ready,
    })


@login_required
def kds_advance(request, order_id):
    if not _role_required(request.user, ["OWNER", "MANAGER", "CHEF", "WAITER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    order = get_object_or_404(Order, id=order_id, restaurant=_user_restaurant(request.user))
    next_status = {
        "SUBMITTED": "ACCEPTED", "ACCEPTED": "PREPARING", "PREPARING": "READY",
        "READY": "SERVED", "SERVED": "COMPLETED",
    }.get(order.status)

    if next_status:
        with transaction.atomic():
            OrderStatusHistory.objects.create(
                order=order, from_status=order.status, to_status=next_status,
                changed_by=request.user.full_name,
            )
            order.status = next_status
            order.save()

        # Auto-deduct inventory pale oda inakamilika
        if next_status == "COMPLETED":
            from .signals import _deduct_recipe_inventory
            _deduct_recipe_inventory(order, user_label=request.user.full_name)

    return redirect(request.META.get("HTTP_REFERER", "kds_dashboard"))


@login_required
def cashier_dashboard(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    pending_payment = Order.objects.filter(
        restaurant=restaurant, payment_status="PENDING",
    ).exclude(status="CANCELLED").select_related("table")

    return render(request, "core/cashier.html", {
        "restaurant": restaurant, "orders": pending_payment,
    })


@login_required
def confirm_cash(request, order_id):
    if not _role_required(request.user, ["OWNER", "MANAGER", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    order = get_object_or_404(Order, id=order_id, restaurant=_user_restaurant(request.user))

    if request.method == "POST" and order.payment_status != "PAID":
        with transaction.atomic():
            Payment.objects.create(
                order=order, restaurant=order.restaurant, method="CASH",
                amount=order.total_amount, status="PAID",
                confirmed_by=request.user.full_name, confirmed_at=timezone.now(),
            )
            order.payment_status = "PAID"
            order.save()
            messages.success(request, f"Malipo ya cash yamethibitishwa kwa {order.order_number}")

    return redirect("cashier_dashboard")


def _get_table_by_token(token):
    qr = TableQrToken.objects.select_related("table__restaurant").filter(token=token, active=True).first()
    return qr.table if qr else None


def order_menu(request, token):
    from django.db import transaction
    from .models import RestaurantSettings
    try:
        table = _get_table_by_token(token)
    except Exception:
        table = None

    if not table:
        return render(request, "core/invalid_qr.html", status=404)

    restaurant = table.restaurant
    
    # Kinga: Hakikisha settings zipo
    try:
        RestaurantSettings.objects.get_or_create(restaurant=restaurant)
    except Exception:
        pass

    # Kinga: categories
    try:
        categories = restaurant.categories.prefetch_related(
            "items__variants"
        ).filter(items__active=True, items__availability="AVAILABLE").distinct()
    except Exception:
        categories = []

    # Kinga: cart
    cart = request.session.get(f"cart_{token}", {})
    if not isinstance(cart, dict):
        cart = {}

    return render(request, "core/order_menu.html", {
        "restaurant": restaurant, 
        "table": table, 
        "categories": categories, 
        "cart": cart,
    })


@ratelimit(key='ip', rate='30/m', method='POST', block=True)
def order_add(request, token, item_id):
    table = _get_table_by_token(token)
    if not table or request.method != "POST":
        return redirect("order_menu", token=token)

    item = get_object_or_404(MenuItem, id=item_id, restaurant=table.restaurant, active=True, availability="AVAILABLE")
    variant_id = request.POST.get("variant_id") or None
    quantity = int(request.POST.get("quantity", 1))
    notes = request.POST.get("notes", "").strip()

    variant = MenuItemVariant.objects.filter(id=variant_id, item=item, active=True).first() if variant_id else None
    unit_price = item.price + (variant.price_delta if variant else Decimal("0"))
    line_key = f"{item.id}:{variant_id or 'base'}:{notes}"

    cart = request.session.get(f"cart_{token}", {})
    if line_key in cart:
        cart[line_key]["quantity"] += quantity
    else:
        cart[line_key] = {
            "item_id": str(item.id),
            "variant_id": str(variant.id) if variant else None,
            "name": item.name_en + (f" ({variant.name})" if variant else ""),
            "unit_price": str(unit_price),
            "quantity": quantity,
            "notes": notes,
        }
    request.session[f"cart_{token}"] = cart
    messages.success(request, f"{item.name_en} imeongezwa.")
    return redirect("order_menu", token=token)


def order_cart(request, token):
    table = _get_table_by_token(token)
    if not table:
        return render(request, "core/invalid_qr.html", status=404)
    cart = request.session.get(f"cart_{token}", {})
    subtotal = sum(Decimal(v["unit_price"]) * v["quantity"] for v in cart.values())
    settings = table.restaurant.settings
    tax = (subtotal * settings.tax_pct / 100) if settings else Decimal("0")
    service = (subtotal * settings.service_charge_pct / 100) if settings else Decimal("0")
    total = subtotal + tax + service
    return render(request, "core/order_cart.html", {
        "table": table, "restaurant": table.restaurant, "cart": cart,
        "subtotal": subtotal, "tax": tax, "service": service, "total": total,
    })


@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def order_checkout(request, token):
    table = _get_table_by_token(token)
    if not table or request.method != "POST":
        return redirect("order_menu", token=token)

    cart = request.session.get(f"cart_{token}", {})
    if not cart:
        messages.warning(request, "Cart yako ni tupu.")
        return redirect("order_menu", token=token)

    restaurant = table.restaurant
    settings = restaurant.settings

    with transaction.atomic():
        subtotal = Decimal("0")
        lines = []
        removed = []
        for line in cart.values():
            item = MenuItem.objects.filter(
                id=line["item_id"], restaurant=restaurant,
                availability="AVAILABLE", active=True,
            ).first()
            if not item:
                removed.append(line["name"])
                continue

            variant = None
            if line["variant_id"]:
                variant = MenuItemVariant.objects.filter(
                    id=line["variant_id"], item=item, active=True,
                ).first()

            unit_price = item.price + (variant.price_delta if variant else Decimal("0"))
            line_total = unit_price * line["quantity"]
            subtotal += line_total
            lines.append({
                "item": item, "variant": variant, "name": line["name"],
                "unit_price": unit_price, "quantity": line["quantity"],
                "line_total": line_total, "notes": line["notes"],
            })

        if not lines:
            messages.error(request, "Bidhaa zote kwenye cart hazipatikani sasa. Tafadhali ongeza tena.")
            return redirect("order_menu", token=token)

        if removed:
            messages.warning(request, "Bidhaa hizi hazipatikani na zimeondolewa: " + ", ".join(removed))

        tax = (subtotal * settings.tax_pct / 100) if settings else Decimal("0")
        service = (subtotal * settings.service_charge_pct / 100) if settings else Decimal("0")
        total = subtotal + tax + service

        session, _ = DiningSession.objects.get_or_create(restaurant=restaurant, table=table, status="OPEN")
        order = Order.objects.create(
            order_number=Order.next_order_number(restaurant),
            restaurant=restaurant, table=table, session=session,
            type="DINE_IN", status="SUBMITTED", payment_status="PENDING",
            subtotal=subtotal, tax_amount=tax, service_charge=service, total_amount=total,
            customer_name=request.POST.get("customer_name", ""),
            customer_phone=request.POST.get("customer_phone", ""),
        )
        for l in lines:
            OrderItem.objects.create(
                order=order, item=l["item"], variant=l["variant"],
                name_snapshot=l["name"], unit_price=l["unit_price"],
                quantity=l["quantity"], line_total=l["line_total"], notes=l["notes"],
            )
        OrderStatusHistory.objects.create(order=order, to_status="SUBMITTED", changed_by="CUSTOMER")
        table.status = "OCCUPIED"
        table.save()

    request.session[f"cart_{token}"] = {}
    return redirect("order_confirmation", order_id=order.id)


def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "core/order_confirmation.html", {"order": order})
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# REPORTS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
@login_required
def reports(request):
    from django.db.models import Count, Avg
    from datetime import datetime, timedelta

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "ACCOUNTANT", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    today = timezone.now().date()
    from_str = request.GET.get("from", (today - timedelta(days=7)).isoformat())
    to_str = request.GET.get("to", today.isoformat())
    try:
        from_date = datetime.strptime(from_str, "%Y-%m-%d").date()
        to_date = datetime.strptime(to_str, "%Y-%m-%d").date()
    except ValueError:
        from_date, to_date = today - timedelta(days=7), today

    orders = Order.objects.filter(
        restaurant=restaurant,
        created_at__date__gte=from_date,
        created_at__date__lte=to_date,
    )

    paid = orders.filter(payment_status="PAID")
    total_sales = paid.aggregate(s=Sum("total_amount"))["s"] or 0
    total_orders = orders.count()
    completed = orders.filter(status="COMPLETED").count()
    avg = paid.aggregate(a=Avg("total_amount"))["a"] or 0

    # Top items
    top_items = (
        OrderItem.objects
        .filter(order__in=paid)
        .values("name_snapshot")
        .annotate(qty=Sum("quantity"), revenue=Sum("line_total"))
        .order_by("-qty")[:10]
    )

    # By payment method
    from .models import Payment
    by_payment = (
        Payment.objects
        .filter(restaurant=restaurant, status="PAID",
                created_at__date__gte=from_date, created_at__date__lte=to_date)
        .values("method")
        .annotate(count=Count("id"), total=Sum("amount"))
        .order_by("-total")
    )

    return render(request, "core/reports.html", {
        "restaurant": restaurant,
        "from_date": from_date.isoformat(), "to_date": to_date.isoformat(),
        "total_sales": total_sales, "total_orders": total_orders,
        "completed_orders": completed, "avg_order": avg,
        "top_items": top_items, "by_payment": by_payment,
    })


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# RECEIPT (printable, no auth for customers)
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
def order_receipt(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "core/receipt.html", {"order": order})

from django.contrib.auth import logout as auth_logout
from django.shortcuts import redirect

def logout_view(request):
    auth_logout(request)
    return redirect("login")

# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# SETTINGS (Phase B)
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
@login_required
def settings_view(request):
    from .forms import SettingsForm, RestaurantForm
    from .audit import log_action
    from .models import RestaurantSettings

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    rsettings, _ = RestaurantSettings.objects.get_or_create(restaurant=restaurant)

    if request.method == "POST":
        rest_form = RestaurantForm(request.POST, instance=restaurant)
        set_form = SettingsForm(request.POST, instance=rsettings)
        if rest_form.is_valid() and set_form.is_valid():
            rest_form.save()
            set_form.save()
            log_action(request.user, restaurant, "UPDATE", "Settings", details="Mabadiliko ya mipangilio", request=request)
            messages.success(request, "Mipangilio imehifadhiwa.")
            return redirect("settings_view")
    else:
        rest_form = RestaurantForm(instance=restaurant)
        set_form = SettingsForm(instance=rsettings)

    return render(request, "core/settings.html", {
        "restaurant": restaurant, "rest_form": rest_form, "set_form": set_form,
    })


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# TABLES
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
@login_required
def tables_view(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "RECEPTIONIST"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    tables = restaurant.tables.select_related("area", "qr_token").order_by("label")
    return render(request, "core/tables.html", {"restaurant": restaurant, "tables": tables})


@login_required
def table_create(request):
    from .forms import TableForm
    from .audit import log_action
    from .models import TableQrToken

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        form = TableForm(request.POST, restaurant=restaurant)
        if form.is_valid():
            table = form.save(commit=False)
            table.restaurant = restaurant
            table.save()
            TableQrToken.objects.get_or_create(table=table)
            log_action(request.user, restaurant, "CREATE", "Table", entity_id=table.id, details=f"Meza {table.label}", request=request)
            messages.success(request, f"Meza {table.label} imeundwa.")
            return redirect("tables_view")
    else:
        form = TableForm(restaurant=restaurant)

    return render(request, "core/table_form.html", {"restaurant": restaurant, "form": form, "action": "Unda"})


@login_required
def table_delete(request, table_id):
    from .audit import log_action
    from .models import RestaurantTable

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    table = get_object_or_404(RestaurantTable, id=table_id, restaurant=restaurant)
    if request.method == "POST":
        label = table.label
        log_action(request.user, restaurant, "DELETE", "Table", entity_id=table.id, details=f"Meza {label} imefutwa", request=request)
        table.delete()
        messages.success(request, f"Meza {label} imefutwa.")
    return redirect("tables_view")


@login_required
def table_print_qrs(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    tables = restaurant.tables.select_related("qr_token").order_by("label")
    return render(request, "core/table_qrs_print.html", {"restaurant": restaurant, "tables": tables})


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# MENU
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
@login_required
def menu_view(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    categories = restaurant.categories.prefetch_related("items").order_by("sort_order", "name_en")
    return render(request, "core/menu.html", {"restaurant": restaurant, "categories": categories})


@login_required
def menu_item_create(request):
    from .forms import MenuItemForm
    from .audit import log_action

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES, restaurant=restaurant)
        if form.is_valid():
            item = form.save(commit=False)
            item.restaurant = restaurant
            item.save()
            log_action(request.user, restaurant, "CREATE", "MenuItem", entity_id=item.id, details=f"Bidhaa {item.name_en}", request=request)
            messages.success(request, f"✓ Bidhaa '{item.name_en}' imeongezwa kwenye menyu.")
            return redirect("menu_view")
    else:
        form = MenuItemForm(restaurant=restaurant)

    return render(request, "core/menu_item_form.html", {"restaurant": restaurant, "form": form, "action": "Ongeza"})


@login_required
def menu_item_edit(request, item_id):
    from .forms import MenuItemForm
    from .audit import log_action
    from .models import MenuItem

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    item = get_object_or_404(MenuItem, id=item_id, restaurant=restaurant)

    if request.method == "POST":
        form = MenuItemForm(request.POST, request.FILES, instance=item, restaurant=restaurant)
        if form.is_valid():
            form.save()
            log_action(request.user, restaurant, "UPDATE", "MenuItem", entity_id=item.id, details=f"Bidhaa {item.name_en} imebadilishwa", request=request)
            messages.success(request, f"✓ Bidhaa '{item.name_en}' imehifadhiwa.")
            return redirect("menu_view")
    else:
        form = MenuItemForm(instance=item, restaurant=restaurant)

    return render(request, "core/menu_item_form.html", {"restaurant": restaurant, "form": form, "action": "Hifadhi", "item": item})


@login_required
def menu_item_toggle(request, item_id):
    from .audit import log_action
    from .models import MenuItem

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    item = get_object_or_404(MenuItem, id=item_id, restaurant=restaurant)
    if request.method == "POST":
        item.active = not item.active
        item.save()
        log_action(request.user, restaurant, "UPDATE", "MenuItem", entity_id=item.id, details=f"Bidhaa {item.name_en} → active={item.active}", request=request)
    return redirect("menu_view")


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# CUSTOMERS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
@login_required
def customers_view(request):
    from .models import Customer
    from django.db.models import Q

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    q = request.GET.get("q", "").strip()
    customers = restaurant.customers.all()
    if q:
        customers = customers.filter(Q(name__icontains=q) | Q(phone__icontains=q) | Q(email__icontains=q))

    return render(request, "core/customers.html", {"restaurant": restaurant, "customers": customers, "q": q})


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# NOTIFICATIONS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
@login_required
def notifications_view(request):
    from .models import Notification
    from django.db.models import Q

    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return HttpResponseForbidden("Huna restaurant.")

    employee = request.user.employee
    items = Notification.objects.filter(
        Q(restaurant=restaurant),
        Q(role="") | Q(role=employee.role) | Q(recipient=request.user),
    ).order_by("-created_at")[:100]

    return render(request, "core/notifications.html", {"restaurant": restaurant, "items": items})


@login_required
def notification_open(request, notif_id):
    from .models import Notification

    restaurant = _user_restaurant(request.user)
    notif = get_object_or_404(Notification, id=notif_id, restaurant=restaurant)
    notif.is_read = True
    notif.save()
    return redirect(notif.link or "/notifications/")


@login_required
def notifications_mark_all(request):
    from .models import Notification
    from django.db.models import Q

    restaurant = _user_restaurant(request.user)
    employee = request.user.employee
    Notification.objects.filter(
        Q(restaurant=restaurant),
        Q(role="") | Q(role=employee.role) | Q(recipient=request.user),
        is_read=False,
    ).update(is_read=True)
    messages.success(request, "Zote zimewekwa kama zilizosomwa.")
    return redirect("notifications_view")


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# AUDIT LOG
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
@login_required
def audit_view(request):
    from .models import AuditLog

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "ACCOUNTANT"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    logs = AuditLog.objects.filter(restaurant=restaurant).select_related("user")[:200]
    return render(request, "core/audit.html", {"restaurant": restaurant, "logs": logs})

# ═══════════════════════════════════════════════════
# INVENTORY
# ═══════════════════════════════════════════════════
@login_required
def inventory_view(request):
    from .models import InventoryItem

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER", "CHEF"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    items = restaurant.inventory_items.filter(active=True).select_related("category").order_by("name")
    low_stock = [i for i in items if i.is_low_stock]
    total_value = sum((i.stock_value for i in items), 0)

    return render(request, "core/inventory.html", {
        "restaurant": restaurant, "items": items,
        "low_stock": low_stock, "total_value": total_value,
    })


@login_required
def inventory_item_create(request):
    from .forms import InventoryItemForm
    from .audit import log_action
    from .models import InventoryTransaction

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        form = InventoryItemForm(request.POST, restaurant=restaurant)
        if form.is_valid():
            item = form.save(commit=False)
            item.restaurant = restaurant
            item.save()
            if item.current_stock > 0:
                InventoryTransaction.objects.create(
                    restaurant=restaurant, item=item, type="OPENING",
                    quantity=item.current_stock, unit_cost=item.unit_cost,
                    notes="Stock ya kuanzia", created_by=request.user.full_name,
                )
            log_action(request.user, restaurant, "CREATE", "InventoryItem",
                       entity_id=item.id, details=f"Stock {item.name}", request=request)
            messages.success(request, f"{item.name} imeongezwa.")
            return redirect("inventory_view")
    else:
        form = InventoryItemForm(restaurant=restaurant)

    return render(request, "core/inventory_item_form.html",
                  {"restaurant": restaurant, "form": form, "action": "Ongeza"})


@login_required
def inventory_item_edit(request, item_id):
    from .forms import InventoryItemForm
    from .audit import log_action
    from .models import InventoryItem

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    item = get_object_or_404(InventoryItem, id=item_id, restaurant=restaurant)

    if request.method == "POST":
        form = InventoryItemForm(request.POST, instance=item, restaurant=restaurant)
        if form.is_valid():
            form.save()
            log_action(request.user, restaurant, "UPDATE", "InventoryItem",
                       entity_id=item.id, details=f"Stock {item.name}", request=request)
            messages.success(request, f"{item.name} imehifadhiwa.")
            return redirect("inventory_view")
    else:
        form = InventoryItemForm(instance=item, restaurant=restaurant)

    return render(request, "core/inventory_item_form.html",
                  {"restaurant": restaurant, "form": form, "action": "Hifadhi", "item": item})


@login_required
def inventory_transaction_create(request, item_id):
    from .forms import InventoryTransactionForm
    from .audit import log_action
    from .models import InventoryItem

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    item = get_object_or_404(InventoryItem, id=item_id, restaurant=restaurant)

    if request.method == "POST":
        form = InventoryTransactionForm(request.POST, restaurant=restaurant)
        if form.is_valid():
            tx = form.save(commit=False)
            tx.restaurant = restaurant
            tx.created_by = request.user.full_name
            tx.save()
            item.current_stock = (item.current_stock or 0) + tx.quantity
            item.save()
            log_action(request.user, restaurant, "CREATE", "InventoryTransaction",
                       entity_id=tx.id, details=f"{tx.type} {item.name} {tx.quantity}", request=request)
            messages.success(request, f"{item.name}: stock imesasishwa.")
            return redirect("inventory_view")
    else:
        form = InventoryTransactionForm(restaurant=restaurant, initial={"item": item})

    return render(request, "core/inventory_tx_form.html",
                  {"restaurant": restaurant, "form": form, "item": item})


@login_required
def inventory_transactions_list(request):
    from .models import InventoryTransaction

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER", "ACCOUNTANT"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    txs = restaurant.inventory_transactions.select_related("item").order_by("-created_at")[:200]
    return render(request, "core/inventory_transactions.html",
                  {"restaurant": restaurant, "transactions": txs})


# ═══════════════════════════════════════════════════
# RECIPES
# ═══════════════════════════════════════════════════
@login_required
def recipes_view(request):
    from .models import MenuItem

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "CHEF"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    items = restaurant.menu_items.filter(active=True).select_related("recipe").order_by("name_en")
    return render(request, "core/recipes.html", {"restaurant": restaurant, "items": items})


@login_required
def recipe_edit(request, item_id):
    from .forms import RecipeIngredientFormSet
    from .audit import log_action
    from .models import MenuItem, Recipe

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "CHEF"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    item = get_object_or_404(MenuItem, id=item_id, restaurant=restaurant)
    recipe, _ = Recipe.objects.get_or_create(menu_item=item)

    if request.method == "POST":
        formset = RecipeIngredientFormSet(request.POST, instance=recipe)
        if formset.is_valid():
            formset.save()
            log_action(request.user, restaurant, "UPDATE", "Recipe",
                       entity_id=recipe.id, details=f"Recipe {item.name_en}", request=request)
            messages.success(request, f"Recipe ya {item.name_en} imehifadhiwa.")
            return redirect("recipes_view")
    else:
        formset = RecipeIngredientFormSet(instance=recipe)

    return render(request, "core/recipe_edit.html", {
        "restaurant": restaurant, "item": item, "recipe": recipe, "formset": formset,
    })


# ═══════════════════════════════════════════════════
# SUPPLIERS
# ═══════════════════════════════════════════════════
@login_required
def suppliers_view(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    suppliers = restaurant.suppliers.filter(active=True).order_by("name")
    return render(request, "core/suppliers.html",
                  {"restaurant": restaurant, "suppliers": suppliers})


@login_required
def supplier_create(request):
    from .forms import SupplierForm
    from .audit import log_action

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        form = SupplierForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False)
            s.restaurant = restaurant
            s.save()
            log_action(request.user, restaurant, "CREATE", "Supplier",
                       entity_id=s.id, details=f"Supplier {s.name}", request=request)
            messages.success(request, f"Supplier {s.name} imeongezwa.")
            return redirect("suppliers_view")
    else:
        form = SupplierForm()

    return render(request, "core/supplier_form.html",
                  {"restaurant": restaurant, "form": form, "action": "Ongeza"})


# ═══════════════════════════════════════════════════
# PURCHASE ORDERS
# ═══════════════════════════════════════════════════
@login_required
def purchase_orders_view(request):
    from .models import PurchaseOrder

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    pos = restaurant.purchase_orders.select_related("supplier").order_by("-created_at")[:100]
    return render(request, "core/purchase_orders.html",
                  {"restaurant": restaurant, "purchase_orders": pos})


@login_required
def purchase_order_receive(request, po_id):
    from .audit import log_action
    from .models import PurchaseOrder, InventoryTransaction, InventoryItem

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "STOREKEEPER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    po = get_object_or_404(PurchaseOrder, id=po_id, restaurant=restaurant)

    if request.method == "POST" and po.status != "RECEIVED":
        with transaction.atomic():
            for line in po.items.select_related("inventory_item"):
                InventoryTransaction.objects.create(
                    restaurant=restaurant, item=line.inventory_item,
                    type="PURCHASE", quantity=line.quantity, unit_cost=line.unit_cost,
                    reference=po.po_number,
                    notes=f"Kupokea {po.po_number}",
                    created_by=request.user.full_name,
                )
                InventoryItem.objects.filter(pk=line.inventory_item.pk).update(
                    current_stock=line.inventory_item.current_stock + line.quantity
                )
            po.status = "RECEIVED"
            po.received_at = timezone.now()
            po.save()
            log_action(request.user, restaurant, "UPDATE", "PurchaseOrder",
                       entity_id=po.id, details=f"PO {po.po_number} imepokelewa", request=request)
        messages.success(request, f"{po.po_number}: stock imeongezwa.")

    return redirect("purchase_orders_view")


# ═══════════════════════════════════════════════════
# EXPENSES
# ═══════════════════════════════════════════════════
@login_required
def expenses_view(request):
    from .models import Expense

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "ACCOUNTANT", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    expenses = restaurant.expenses.select_related("category").order_by("-expense_date")[:100]
    total_approved = sum((e.amount for e in expenses if e.status == "APPROVED"), 0)
    return render(request, "core/expenses.html", {
        "restaurant": restaurant, "expenses": expenses, "total_approved": total_approved,
    })


@login_required
def expense_create(request):
    from .forms import ExpenseForm
    from .audit import log_action

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "ACCOUNTANT", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        form = ExpenseForm(request.POST, restaurant=restaurant)
        if form.is_valid():
            e = form.save(commit=False)
            e.restaurant = restaurant
            e.recorded_by = request.user.full_name
            if request.user.employee.role in ["OWNER", "MANAGER"]:
                e.status = "APPROVED"
                e.approved_by = request.user.full_name
                e.approved_at = timezone.now()
            e.save()
            log_action(request.user, restaurant, "CREATE", "Expense",
                       entity_id=e.id, details=f"Expense {e.description} TZS {e.amount}", request=request)
            messages.success(request, "Gharama imeandikwa.")
            return redirect("expenses_view")
    else:
        form = ExpenseForm(restaurant=restaurant, initial={"expense_date": timezone.now().date()})

    return render(request, "core/expense_form.html",
                  {"restaurant": restaurant, "form": form, "action": "Ongeza"})


@login_required
def expense_approve(request, expense_id):
    from .audit import log_action
    from .models import Expense

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    expense = get_object_or_404(Expense, id=expense_id, restaurant=restaurant)
    action = request.POST.get("action")

    if request.method == "POST" and action in ["APPROVED", "REJECTED"]:
        expense.status = action
        expense.approved_by = request.user.full_name
        expense.approved_at = timezone.now()
        expense.save()
        log_action(request.user, restaurant, "UPDATE", "Expense",
                   entity_id=expense.id, details=f"Expense {action}", request=request)
        messages.success(request, f"Gharama imewekwa: {action}")

    return redirect("expenses_view")


# ═══════════════════════════════════════════════════
# PROFIT REPORT (Inventory + Expenses + Sales)
# ═══════════════════════════════════════════════════
@login_required
def profit_report(request):
    from datetime import datetime, timedelta
    from django.db.models import Sum
    from .models import Payment, Expense, InventoryTransaction

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "ACCOUNTANT"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    today = timezone.now().date()
    from_str = request.GET.get("from", (today - timedelta(days=30)).isoformat())
    to_str = request.GET.get("to", today.isoformat())
    try:
        from_date = datetime.strptime(from_str, "%Y-%m-%d").date()
        to_date = datetime.strptime(to_str, "%Y-%m-%d").date()
    except ValueError:
        from_date, to_date = today - timedelta(days=30), today

    sales = Order.objects.filter(
        restaurant=restaurant, payment_status="PAID",
        created_at__date__gte=from_date, created_at__date__lte=to_date,
    ).aggregate(s=Sum("total_amount"))["s"] or 0

    expenses = Expense.objects.filter(
        restaurant=restaurant, status="APPROVED",
        expense_date__gte=from_date, expense_date__lte=to_date,
    ).aggregate(s=Sum("amount"))["s"] or 0

    usage_cost = InventoryTransaction.objects.filter(
        restaurant=restaurant, type="USAGE",
        created_at__date__gte=from_date, created_at__date__lte=to_date,
    ).aggregate(s=Sum("quantity"))["s"] or 0

    gross_profit = sales - expenses

    return render(request, "core/profit_report.html", {
        "restaurant": restaurant, "from_date": from_date.isoformat(), "to_date": to_date.isoformat(),
        "sales": sales, "expenses": expenses, "gross_profit": gross_profit,
    })

# ═══════════════════════════════════════════════════
# EMPLOYEES (Phase D)
# ═══════════════════════════════════════════════════
@login_required
def employees_view(request):
    from django.db.models import Q, Count

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    role_filter = request.GET.get("role", "")
    status_filter = request.GET.get("status", "")
    search = request.GET.get("q", "").strip()

    employees = restaurant.employees.select_related("user").order_by(
        # Owner kwanza, kisha Manager, n.k.
        "role", "user__full_name"
    )

    if role_filter:
        employees = employees.filter(role=role_filter)
    if status_filter:
        employees = employees.filter(status=status_filter)
    if search:
        employees = employees.filter(
            Q(user__full_name__icontains=search) |
            Q(user__email__icontains=search) |
            Q(user__phone__icontains=search)
        )

    # Stats (kutoka employees WOTE wa restaurant, bila filter)
    all_employees = restaurant.employees.all()
    stats = {
        "total": all_employees.count(),
        "active": all_employees.filter(status="ACTIVE").count(),
        "owner": all_employees.filter(role="OWNER").count(),
        "roles": len(set(all_employees.values_list("role", flat=True))),
    }

    return render(request, "core/employees.html", {
        "restaurant": restaurant,
        "employees": employees,
        "stats": stats,
        "role_filter": role_filter,
        "status_filter": status_filter,
        "search": search,
    })


@login_required
def employee_create(request):
    from .forms import EmployeeCreateForm
    from .audit import log_action
    from .models import Employee
    from django.contrib.auth import get_user_model

    User = get_user_model()
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        form = EmployeeCreateForm(request.POST, restaurant=restaurant)
        if form.is_valid():
            user = User.objects.create_user(
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
                full_name=form.cleaned_data["full_name"],
                phone=form.cleaned_data.get("phone", ""),
            )
            Employee.objects.create(
                user=user, restaurant=restaurant, role=form.cleaned_data["role"],
            )
            log_action(request.user, restaurant, "CREATE", "Employee",
                       entity_id=user.id, details=f"{user.full_name} ({form.cleaned_data['role']})",
                       request=request)
            messages.success(request, f"{user.full_name} ameongezwa kama {form.cleaned_data['role']}.")
            return redirect("employees_view")
    else:
        form = EmployeeCreateForm(restaurant=restaurant)

    return render(request, "core/employee_form.html",
                  {"restaurant": restaurant, "form": form, "action": "Ongeza"})


@login_required
def employee_edit(request, emp_id):
    from .forms import EmployeeEditForm
    from .audit import log_action
    from .models import Employee

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    emp = get_object_or_404(Employee, id=emp_id, restaurant=restaurant)
    if emp.role == "OWNER" and request.user.employee.role != "OWNER":
        return HttpResponseForbidden("Huwezi kubadili Owner mwingine.")

    if request.method == "POST":
        form = EmployeeEditForm(request.POST)
        if form.is_valid():
            emp.user.full_name = form.cleaned_data["full_name"]
            emp.user.phone = form.cleaned_data.get("phone", "")
            emp.user.save()
            emp.role = form.cleaned_data["role"]
            emp.status = form.cleaned_data["status"]
            emp.save()
            log_action(request.user, restaurant, "UPDATE", "Employee",
                       entity_id=emp.id, details=f"{emp.user.full_name} – {emp.role} ({emp.status})",
                       request=request)
            messages.success(request, "Taarifa za mfanyakazi zimehifadhiwa.")
            return redirect("employees_view")
    else:
        form = EmployeeEditForm(initial={
            "full_name": emp.user.full_name, "phone": emp.user.phone,
            "role": emp.role, "status": emp.status,
        })

    return render(request, "core/employee_form.html",
                  {"restaurant": restaurant, "form": form, "action": "Hifadhi", "emp": emp})


@login_required
def employee_toggle(request, emp_id):
    from .audit import log_action
    from .models import Employee

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    emp = get_object_or_404(Employee, id=emp_id, restaurant=restaurant)
    if emp.role == "OWNER":
        return HttpResponseForbidden("Owner hawezi kuzimwa.")

    if request.method == "POST":
        emp.status = "INACTIVE" if emp.status == "ACTIVE" else "ACTIVE"
        emp.save()
        log_action(request.user, restaurant, "UPDATE", "Employee",
                   entity_id=emp.id, details=f"{emp.user.full_name} → {emp.status}", request=request)
    return redirect("employees_view")


# ═══════════════════════════════════════════════════
# CASHIER SHIFTS (Phase D)
# ═══════════════════════════════════════════════════
@login_required
def my_shift(request):
    from .models import CashierShift

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    shift = CashierShift.objects.filter(
        restaurant=restaurant, cashier=request.user, status="OPEN",
    ).first()

    history = CashierShift.objects.filter(restaurant=restaurant).select_related("cashier")[:20]

    return render(request, "core/my_shift.html", {
        "restaurant": restaurant, "shift": shift, "history": history,
    })


@login_required
def shift_open(request):
    from .forms import ShiftOpenForm
    from .audit import log_action
    from .models import CashierShift

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER", "CASHIER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    existing = CashierShift.objects.filter(restaurant=restaurant, cashier=request.user, status="OPEN").first()
    if existing:
        messages.warning(request, "Una shift iliyo wazi tayari.")
        return redirect("my_shift")

    if request.method == "POST":
        form = ShiftOpenForm(request.POST)
        if form.is_valid():
            shift = CashierShift.objects.create(
                restaurant=restaurant, cashier=request.user,
                opening_cash=form.cleaned_data["opening_cash"],
            )
            log_action(request.user, restaurant, "CREATE", "CashierShift",
                       entity_id=shift.id, details=f"Shift opened TZS {shift.opening_cash}", request=request)
            messages.success(request, "Shift imefunguliwa.")
            return redirect("my_shift")
    else:
        form = ShiftOpenForm()

    return render(request, "core/shift_open.html", {"restaurant": restaurant, "form": form})


@login_required
def shift_close(request, shift_id):
    from .forms import ShiftCloseForm
    from .audit import log_action
    from .models import CashierShift

    restaurant = _user_restaurant(request.user)
    shift = get_object_or_404(CashierShift, id=shift_id, restaurant=restaurant)

    if shift.cashier != request.user and not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Huwezi kufunga shift ya mwingine.")

    if shift.status == "CLOSED":
        messages.warning(request, "Shift hii imefungwa tayari.")
        return redirect("my_shift")

    if request.method == "POST":
        form = ShiftCloseForm(request.POST)
        if form.is_valid():
            shift.closed_at = timezone.now()
            shift.expected_cash = (shift.opening_cash or 0) + shift.cash_received
            shift.closing_cash_declared = form.cleaned_data["closing_cash_declared"]
            shift.variance = shift.closing_cash_declared - shift.expected_cash
            shift.notes = form.cleaned_data.get("notes", "")
            shift.status = "CLOSED"
            shift.save()
            log_action(request.user, restaurant, "UPDATE", "CashierShift",
                       entity_id=shift.id,
                       details=f"Closed: expected {shift.expected_cash}, declared {shift.closing_cash_declared}, variance {shift.variance}",
                       request=request)
            messages.success(request, "Shift imefungwa. Angalia reconciliation.")
            return redirect("shift_reconciliation", shift_id=shift.id)
    else:
        form = ShiftCloseForm()

    cash_received = shift.cash_received
    expected = (shift.opening_cash or 0) + cash_received
    return render(request, "core/shift_close.html", {
        "restaurant": restaurant, "shift": shift, "form": form,
        "cash_received": cash_received, "expected": expected,
    })


@login_required
def shift_reconciliation(request, shift_id):
    from .models import CashierShift

    restaurant = _user_restaurant(request.user)
    shift = get_object_or_404(CashierShift, id=shift_id, restaurant=restaurant)

    if shift.cashier != request.user and not _role_required(request.user, ["OWNER", "MANAGER", "ACCOUNTANT"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    return render(request, "core/shift_reconciliation.html", {"restaurant": restaurant, "shift": shift})


# ═══════════════════════════════════════════════════
# PUBLIC MENU (Phase D)
# ═══════════════════════════════════════════════════
def public_menu(request, restaurant_id):
    from .models import Restaurant

    restaurant = get_object_or_404(Restaurant, id=restaurant_id, status="ACTIVE")
    categories = restaurant.categories.prefetch_related("items__variants").filter(
        items__active=True, items__availability="AVAILABLE",
    ).distinct()
    return render(request, "core/public_menu.html", {
        "restaurant": restaurant, "categories": categories,
    })


# ═══════════════════════════════════════════════════
# PAYMENT CONFIG (Phase D)
# ═══════════════════════════════════════════════════
@login_required
def payment_config(request):
    from .models import PaymentProviderConfig, Payment

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    methods_raw = [m for m in Payment.METHODS if m[0] != "CASH"]
    method_data = []
    for code, label in methods_raw:
        config, _ = PaymentProviderConfig.objects.get_or_create(
            restaurant=restaurant, method=code, defaults={"enabled": False},
        )
        method_data.append({"code": code, "label": label, "config": config})

    return render(request, "core/payment_config.html", {
        "restaurant": restaurant, "methods": method_data,
    })


@login_required
def payment_config_save(request, method):
    from .models import PaymentProviderConfig
    from .audit import log_action

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        cfg, _ = PaymentProviderConfig.objects.get_or_create(restaurant=restaurant, method=method)
        cfg.enabled = request.POST.get("enabled") == "on"
        cfg.api_key = request.POST.get("api_key", "")
        cfg.api_secret = request.POST.get("api_secret", "")
        cfg.merchant_id = request.POST.get("merchant_id", "")
        cfg.callback_url = request.POST.get("callback_url", "")
        cfg.save()
        log_action(request.user, restaurant, "UPDATE", "PaymentConfig",
                   entity_id=cfg.id, details=f"{method} → enabled={cfg.enabled}", request=request)
        messages.success(request, f"Mipangilio ya {method} imehifadhiwa.")

    return redirect("payment_config")

# ═══════════════════════════════════════════════════
# MENU CATEGORY CREATE (owner anaweza kuongeza kundi)
# ═══════════════════════════════════════════════════
@login_required
def menu_category_create(request):
    from .forms import MenuCategoryForm
    from .audit import log_action
    from .models import MenuCategory

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        form = MenuCategoryForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.restaurant = restaurant
            cat.save()
            log_action(request.user, restaurant, "CREATE", "MenuCategory",
                       entity_id=cat.id, details=f"Kundi {cat.name_en}", request=request)
            messages.success(request, f"Kundi '{cat.name_en}' limeongezwa.")
            return redirect("menu_view")
    else:
        next_sort = restaurant.categories.count() + 1
        form = MenuCategoryForm(initial={"sort_order": next_sort})

    return render(request, "core/menu_category_form.html", {
        "restaurant": restaurant, "form": form,
    })

# ═══════════════════════════════════════════════════
# MENU CATEGORY – Edit / Delete
# ═══════════════════════════════════════════════════
@login_required
def menu_category_edit(request, cat_id):
    from .forms import MenuCategoryForm
    from .audit import log_action
    from .models import MenuCategory

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    cat = get_object_or_404(MenuCategory, id=cat_id, restaurant=restaurant)

    if request.method == "POST":
        form = MenuCategoryForm(request.POST, instance=cat)
        if form.is_valid():
            form.save()
            log_action(request.user, restaurant, "UPDATE", "MenuCategory",
                       entity_id=cat.id, details=f"Kundi {cat.name_en}", request=request)
            messages.success(request, f"Kundi '{cat.name_en}' limehifadhiwa.")
            return redirect("menu_view")
    else:
        form = MenuCategoryForm(instance=cat)

    return render(request, "core/menu_category_form.html", {
        "restaurant": restaurant, "form": form, "action": "Hifadhi", "cat": cat,
    })


@login_required
def menu_category_delete(request, cat_id):
    from .audit import log_action
    from .models import MenuCategory

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    cat = get_object_or_404(MenuCategory, id=cat_id, restaurant=restaurant)

    if request.method == "POST":
        # Kagua kama kundi lina bidhaa
        item_count = cat.items.count()
        if item_count > 0:
            messages.error(
                request,
                f"Huwezi kufuta kundi '{cat.name_en}' – lina bidhaa {item_count}. "
                f"Futa au hamishia bidhaa hizo kwenye kundi lingine kwanza."
            )
            return redirect("menu_view")

        name = cat.name_en
        log_action(request.user, restaurant, "DELETE", "MenuCategory",
                   entity_id=cat.id, details=f"Kundi {name} limefutwa", request=request)
        cat.delete()
        messages.success(request, f"Kundi '{name}' limefutwa.")

    return redirect("menu_view")


# ═══════════════════════════════════════════════════
# MANAGER MONITORING DASHBOARD
# ═══════════════════════════════════════════════════
@login_required
def manager_monitor(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")
    return render(request, "core/manager_monitor.html", {"restaurant": restaurant})


# ═══════════════════════════════════════════════════
# DEVICE MANAGEMENT (Spec §6)
# ═══════════════════════════════════════════════════
@login_required
def devices_view(request):
    from .models import Device

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    devices = restaurant.devices.select_related(
        "kitchen_station", "assigned_employee__user"
    ).order_by("device_type", "name")

    # Stats
    stats = {
        "total": devices.count(),
        "active": devices.filter(active=True).count(),
        "kitchen": devices.filter(device_type="KITCHEN").count(),
        "waiter": devices.filter(device_type="WAITER").count(),
    }

    return render(request, "core/devices.html", {
        "restaurant": restaurant,
        "devices": devices,
        "stats": stats,
    })


@login_required
def device_create(request):
    from .audit import log_action
    from .models import Device

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        device_type = request.POST.get("device_type", "KITCHEN")
        station_id = request.POST.get("kitchen_station") or None
        sound_enabled = request.POST.get("sound_enabled") == "on"

        if not name:
            messages.error(request, "Jina la kifaa linahitajika.")
        else:
            from .models import KitchenStation
            station = None
            if station_id and device_type == "KITCHEN":
                station = KitchenStation.objects.filter(
                    id=station_id, restaurant=restaurant,
                ).first()

            Device.objects.create(
                restaurant=restaurant,
                name=name,
                device_type=device_type,
                kitchen_station=station,
                sound_enabled=sound_enabled,
                active=True,
            )
            log_action(request.user, restaurant, "CREATE", "Device",
                       details=f"Kifaa {name} ({device_type})", request=request)
            messages.success(request, f"✓ Kifaa '{name}' kimeongezwa.")
            return redirect("devices_view")

    return render(request, "core/device_form.html", {
        "restaurant": restaurant,
        "stations": restaurant.kitchen_stations.all(),
        "action": "Ongeza",
    })


@login_required
def device_edit(request, device_id):
    from .audit import log_action
    from .models import Device, KitchenStation

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    device = get_object_or_404(Device, id=device_id, restaurant=restaurant)

    if request.method == "POST":
        device.name = (request.POST.get("name") or "").strip()
        device.device_type = request.POST.get("device_type", device.device_type)
        station_id = request.POST.get("kitchen_station") or None
        if station_id and device.device_type == "KITCHEN":
            device.kitchen_station = KitchenStation.objects.filter(
                id=station_id, restaurant=restaurant,
            ).first()
        else:
            device.kitchen_station = None
        device.sound_enabled = request.POST.get("sound_enabled") == "on"
        device.save()
        log_action(request.user, restaurant, "UPDATE", "Device",
                   entity_id=device.id, details=f"Kifaa {device.name}", request=request)
        messages.success(request, f"✓ Kifaa '{device.name}' kimehifadhiwa.")
        return redirect("devices_view")

    return render(request, "core/device_form.html", {
        "restaurant": restaurant,
        "device": device,
        "stations": restaurant.kitchen_stations.all(),
        "action": "Hifadhi",
    })


@login_required
def device_toggle(request, device_id):
    from .audit import log_action
    from .models import Device

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    device = get_object_or_404(Device, id=device_id, restaurant=restaurant)

    if request.method == "POST":
        device.active = not device.active
        device.save(update_fields=["active"])
        log_action(request.user, restaurant, "UPDATE", "Device",
                   entity_id=device.id,
                   details=f"Kifaa {device.name} → {'active' if device.active else 'inactive'}",
                   request=request)
        messages.success(
            request,
            f"Kifaa '{device.name}' {'kimewashwa' if device.active else 'kimezimwa'}."
        )

    return redirect("devices_view")


@login_required
def device_delete(request, device_id):
    from .audit import log_action
    from .models import Device

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    device = get_object_or_404(Device, id=device_id, restaurant=restaurant)

    if request.method == "POST":
        name = device.name
        log_action(request.user, restaurant, "DELETE", "Device",
                   entity_id=device.id, details=f"Kifaa {name} kimefutwa", request=request)
        device.delete()
        messages.success(request, f"Kifaa '{name}' kimefutwa.")

    return redirect("devices_view")


@login_required
def device_print_qr(request, device_id):
    """Onyesha QR code kubwa kwa print – mfanyakazi ana-scan kwenye simu yake."""
    from .models import Device

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    device = get_object_or_404(Device, id=device_id, restaurant=restaurant)

    # Build URL to the appropriate dashboard
    DEVICE_URLS = {
        "KITCHEN": "/kds/",
        "WAITER": "/waiter/",
        "MANAGER": "/monitor/",
        "CASHIER": "/cashier/",
        "RECEPTION": "/waiter/",
    }
    device_url = DEVICE_URLS.get(device.device_type, "/dashboard/")

    return render(request, "core/device_qr_print.html", {
        "restaurant": restaurant,
        "device": device,
        "device_url": device_url,
    })
