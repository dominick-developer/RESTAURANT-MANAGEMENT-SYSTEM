"""
Platform Super Administrator views.
Ina-control mfumo mzima – restaurants zote, users, subscriptions.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from django.http import HttpResponseForbidden

from .models import (
    Restaurant, User, Employee, Order, Notification, AuditLog,
)
from .audit import log_action


def _require_platform_admin(request):
    """Rudisha True kama user ni platform admin, la sivyo False."""
    return (
        request.user.is_authenticated
        and getattr(request.user, "is_platform_admin", False)
    )


# ═══════════════════════════════════════════════════
# PLATFORM DASHBOARD
# ═══════════════════════════════════════════════════
@login_required
def platform_dashboard(request):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Ruhusa haitoshi. Hii ni sehemu ya Platform Administrator.")

    today = timezone.now().date()
    week_ago = today - timezone.timedelta(days=7)

    restaurants = Restaurant.objects.all()
    total_restaurants = restaurants.count()
    active_restaurants = restaurants.filter(status="ACTIVE").count()
    suspended_restaurants = restaurants.filter(status="SUSPENDED").count()

    total_users = User.objects.count()
    total_staff = Employee.objects.filter(status="ACTIVE").count()

    orders_today = Order.objects.filter(created_at__date=today)
    total_orders_today = orders_today.count()
    total_revenue_today = (
        orders_today.filter(payment_status="PAID").aggregate(s=Sum("total_amount"))["s"] or 0
    )

    new_restaurants_week = restaurants.filter(created_at__date__gte=week_ago).count()
    recent_restaurants = restaurants.order_by("-created_at")[:5]

    recent_activity = (
        AuditLog.objects
        .select_related("restaurant", "user")
        .order_by("-created_at")[:12]
    )

    top_restaurants = (
        restaurants
        .annotate(order_count=Count("orders"))
        .order_by("-order_count")[:5]
    )

    return render(request, "core/platform/dashboard.html", {
        "total_restaurants": total_restaurants,
        "active_restaurants": active_restaurants,
        "suspended_restaurants": suspended_restaurants,
        "total_users": total_users,
        "total_staff": total_staff,
        "total_orders_today": total_orders_today,
        "total_revenue_today": total_revenue_today,
        "new_restaurants_week": new_restaurants_week,
        "recent_restaurants": recent_restaurants,
        "recent_activity": recent_activity,
        "top_restaurants": top_restaurants,
    })


# ═══════════════════════════════════════════════════
# RESTAURANTS LIST
# ═══════════════════════════════════════════════════
@login_required
def platform_restaurants(request):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    status_filter = request.GET.get("status", "")
    category_filter = request.GET.get("category", "")
    search = request.GET.get("q", "").strip()

    restaurants = Restaurant.objects.all().annotate(
        employee_count=Count("employees", distinct=True),
        order_count=Count("orders", distinct=True),
    ).order_by("-created_at")

    if status_filter:
        restaurants = restaurants.filter(status=status_filter)
    if category_filter:
        restaurants = restaurants.filter(category=category_filter)
    if search:
        restaurants = restaurants.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search) |
            Q(region__icontains=search)
        )

    return render(request, "core/platform/restaurants.html", {
        "restaurants": restaurants,
        "status_filter": status_filter,
        "category_filter": category_filter,
        "search": search,
        "restaurant_categories": Restaurant.CATEGORIES,
    })


# ═══════════════════════════════════════════════════
# RESTAURANT DETAIL
# ═══════════════════════════════════════════════════
@login_required
def platform_restaurant_detail(request, restaurant_id):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    owner = restaurant.employees.filter(role="OWNER").select_related("user").first()

    today = timezone.now().date()
    stats = {
        "employees": restaurant.employees.filter(status="ACTIVE").count(),
        "tables": restaurant.tables.count(),
        "menu_items": restaurant.menu_items.filter(active=True).count(),
        "orders_today": restaurant.orders.filter(created_at__date=today).count(),
        "orders_total": restaurant.orders.count(),
    }

    activity = AuditLog.objects.filter(restaurant=restaurant).order_by("-created_at")[:15]

    return render(request, "core/platform/restaurant_detail.html", {
        "restaurant": restaurant,
        "owner": owner,
        "stats": stats,
        "activity": activity,
    })


# ═══════════════════════════════════════════════════
# RESTAURANT ACTIONS (suspend / activate / delete)
# ═══════════════════════════════════════════════════
@login_required
def platform_restaurant_action(request, restaurant_id, action):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    if request.method != "POST":
        return redirect("platform_restaurant_detail", restaurant_id=restaurant.id)

    if action == "suspend":
        restaurant.status = "SUSPENDED"
        restaurant.save()
        log_action(
            request.user, restaurant, "UPDATE", "Restaurant",
            entity_id=restaurant.id,
            details=f"Platform admin alisimamisha: {restaurant.name}",
            request=request,
        )
        messages.success(request, f"{restaurant.name} imesimamishwa. Hawataweza kuingia.")
    elif action == "activate":
        restaurant.status = "ACTIVE"
        restaurant.save()
        log_action(
            request.user, restaurant, "UPDATE", "Restaurant",
            entity_id=restaurant.id,
            details=f"Platform admin aliwezesha: {restaurant.name}",
            request=request,
        )
        messages.success(request, f"{restaurant.name} imewezeshwa.")
    elif action == "delete":
        name = restaurant.name
        log_action(
            request.user, None, "DELETE", "Restaurant",
            entity_id=restaurant_id,
            details=f"Platform admin alifuta restaurant: {name}",
            request=request,
        )
        restaurant.delete()
        messages.success(request, f"{name} imefutwa kabisa.")
        return redirect("platform_restaurants")
    else:
        return HttpResponseForbidden("Kitendo batili.")

    return redirect("platform_restaurant_detail", restaurant_id=restaurant.id)


# ═══════════════════════════════════════════════════
# PLATFORM USERS
# ═══════════════════════════════════════════════════
@login_required
def platform_users(request):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    search = request.GET.get("q", "").strip()
    users = User.objects.all().order_by("-created_at")

    if search:
        users = users.filter(
            Q(email__icontains=search) |
            Q(full_name__icontains=search) |
            Q(phone__icontains=search)
        )

    return render(request, "core/platform/users.html", {
        "users": users,
        "search": search,
    })


# ═══════════════════════════════════════════════════
# PLATFORM AUDIT
# ═══════════════════════════════════════════════════
@login_required
def platform_audit(request):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    logs = (
        AuditLog.objects
        .select_related("restaurant", "user")
        .order_by("-created_at")[:200]
    )

    return render(request, "core/platform/audit.html", {"logs": logs})