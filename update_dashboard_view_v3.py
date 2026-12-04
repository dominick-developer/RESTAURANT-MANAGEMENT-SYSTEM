from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

pattern = re.compile(
    r'def dashboard\(request\):.*?(?=\n# ═══|\n\ndef |\Z)',
    re.DOTALL
)

new_dashboard = '''def dashboard(request):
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

    restaurants_qs = Restaurant.objects.filter(status="ACTIVE").order_by("name")
    restaurants = restaurants_qs[:20]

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
    })

'''

c = pattern.sub(new_dashboard, c, count=1)
p.write_text(c, encoding="utf-8")
print("[OK] Dashboard view updated (featured + CTAs + all modules)")
