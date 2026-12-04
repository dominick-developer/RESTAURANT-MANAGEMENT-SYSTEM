from pathlib import Path

Path("core/views_credibility.py").write_text('''"""Verified Credibility + Staff Rewards views."""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.http import HttpResponseForbidden
from datetime import timedelta

from .models import (
    Order, Rating, Restaurant, RestaurantCredibility,
    StaffPerformance, Employee,
)


# ═══════════════════════════════════════════════════════════════
# CUSTOMER: RATE COMPLETED ORDER
# ═══════════════════════════════════════════════════════════════

@require_http_methods(["GET", "POST"])
def rate_order(request, order_id):
    """Mteja anarate order iliyokamilika (verified)."""
    order = get_object_or_404(Order, id=order_id)

    # Kinga: order lazima iwe COMPLETED
    if order.status != "COMPLETED":
        messages.error(request, "Unaweza kutoa maoni baada ya oda kukamilika.")
        return redirect("order_confirmation", order_id=order.id)

    # Kinga: rating moja tu kwa order
    if hasattr(order, "rating"):
        messages.info(request, "Tayari umetoa maoni kwa oda hii.")
        return redirect("order_confirmation", order_id=order.id)

    if request.method == "POST":
        food_quality = int(request.POST.get("food_quality", 0))
        cleanliness = int(request.POST.get("cleanliness", 0))
        staff_service = int(request.POST.get("staff_service", 0))
        employee_id = request.POST.get("employee_id", "").strip()
        comment = request.POST.get("comment", "").strip()[:500]

        if not (1 <= food_quality <= 5 and 1 <= cleanliness <= 5 and 1 <= staff_service <= 5):
            messages.error(request, "Tafadhali chagua nyota kwa kila kipengele.")
            return redirect("rate_order", order_id=order.id)

        employee = None
        if employee_id:
            employee = Employee.objects.filter(id=employee_id, restaurant=order.restaurant).first()

        Rating.objects.create(
            order=order,
            restaurant=order.restaurant,
            customer_phone=order.customer_phone,
            employee=employee,
            food_quality=food_quality,
            cleanliness=cleanliness,
            staff_service=staff_service,
            comment=comment,
        )

        messages.success(request, "Asante kwa maoni yako! 🎉")
        return redirect("order_confirmation", order_id=order.id)

    # GET: onyesha form
    staff_list = Employee.objects.filter(
        restaurant=order.restaurant,
        role__in=["WAITER", "CASHIER", "MANAGER"],
        status="ACTIVE",
    ).select_related("user").order_by("user__full_name")

    return render(request, "core/credibility/rate_order.html", {
        "order": order,
        "staff_list": staff_list,
    })


# ═══════════════════════════════════════════════════════════════
# PUBLIC: RESTAURANT CREDIBILITY PROFILE
# ═══════════════════════════════════════════════════════════════

def restaurant_credibility(request, restaurant_id):
    """Public profile ya credibility ya mgahawa."""
    restaurant = get_object_or_404(Restaurant, id=restaurant_id, status="ACTIVE")
    cred, _ = RestaurantCredibility.objects.get_or_create(restaurant=restaurant)

    # Recent reviews (10 za mwisho zenye comment)
    recent_reviews = Rating.objects.filter(
        restaurant=restaurant,
    ).exclude(comment="").select_related("employee__user").order_by("-created_at")[:10]

    # Staff ya mwezi huu
    today = timezone.now().date()
    month_start = today.replace(day=1)
    top_staff = StaffPerformance.objects.filter(
        restaurant=restaurant,
        period_type="MONTH",
        period_start=month_start,
        total_ratings__gt=0,
    ).select_related("employee__user").order_by("-avg_staff_service")[:5]

    return render(request, "core/credibility/restaurant_profile.html", {
        "restaurant": restaurant,
        "credibility": cred,
        "recent_reviews": recent_reviews,
        "top_staff": top_staff,
    })


# ═══════════════════════════════════════════════════════════════
# PUBLIC: STAFF LEADERBOARD
# ═══════════════════════════════════════════════════════════════

def staff_leaderboard(request, restaurant_id):
    """Public leaderboard ya staff."""
    restaurant = get_object_or_404(Restaurant, id=restaurant_id, status="ACTIVE")

    today = timezone.now().date()
    month_start = today.replace(day=1)

    # Monthly leaderboard
    monthly = StaffPerformance.objects.filter(
        restaurant=restaurant,
        period_type="MONTH",
        period_start=month_start,
    ).select_related("employee__user").order_by("-avg_staff_service", "-total_ratings")

    # All-time stats
    from django.db.models import Avg, Count
    all_time = Rating.objects.filter(
        restaurant=restaurant,
        employee__isnull=False,
    ).values(
        "employee__user__full_name",
        "employee__role",
        "employee__id",
    ).annotate(
        total=Count("id"),
        avg=Avg("staff_service"),
    ).order_by("-avg", "-total")[:20]

    return render(request, "core/credibility/leaderboard.html", {
        "restaurant": restaurant,
        "monthly": monthly,
        "all_time": all_time,
        "month_label": today.strftime("%B %Y"),
    })


# ═══════════════════════════════════════════════════════════════
# OWNER: REWARD DISTRIBUTION PANEL
# ═══════════════════════════════════════════════════════════════

@login_required
def reward_distribution(request, restaurant_id):
    """Owner/Manager anaweza kutoa rewards kwa staff."""
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    # Kinga: user lazima awe OWNER/MANAGER wa restaurant hii
    try:
        employee = request.user.employee
        if employee.restaurant_id != restaurant.id or employee.role not in ("OWNER", "MANAGER"):
            return HttpResponseForbidden("Ruhusa haitoshi.")
    except Exception:
        return HttpResponseForbidden("Ruhusa haitoshi.")

    if request.method == "POST":
        perf_id = request.POST.get("perf_id")
        reward = request.POST.get("reward", "").strip()

        if perf_id and reward:
            perf = get_object_or_404(StaffPerformance, id=perf_id, restaurant=restaurant)
            perf.reward_issued = reward
            perf.reward_issued_at = timezone.now()
            perf.save()
            messages.success(request, f"Reward imetolewa kwa {perf.employee.user.full_name}.")
        return redirect("reward_distribution", restaurant_id=restaurant.id)

    today = timezone.now().date()
    month_start = today.replace(day=1)

    performances = StaffPerformance.objects.filter(
        restaurant=restaurant,
        period_type="MONTH",
        period_start=month_start,
    ).select_related("employee__user").order_by("-avg_staff_service")

    return render(request, "core/credibility/reward_panel.html", {
        "restaurant": restaurant,
        "performances": performances,
        "month_label": today.strftime("%B %Y"),
    })
''', encoding="utf-8")
print("[OK] core/views_credibility.py")
