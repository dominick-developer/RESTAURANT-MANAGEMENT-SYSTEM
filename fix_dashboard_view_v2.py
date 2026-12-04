from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# Badilisha dashboard function nzima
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
    from .models import OrderItem, LoyaltyAccount

    # Greeting kulingana na muda
    hour = datetime.now().hour
    if hour < 12:
        greeting = "Habari za asubuhi"
    elif hour < 17:
        greeting = "Habari za mchana"
    else:
        greeting = "Habari za jioni"

    restaurants = Restaurant.objects.filter(status="ACTIVE").order_by("name")[:30]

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

        if loyalty:
            if loyalty_next_at > 0:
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
        "orders": orders,
        "active_order": active_order,
        "active_order_progress": active_order_progress,
        "recent_orders": recent_orders,
        "favorite_items": favorite_items,
        "loyalty": loyalty,
        "loyalty_next_at": loyalty_next_at,
        "loyalty_progress_pct": loyalty_progress_pct,
        "points_remaining": points_remaining,
        "total_spent": total_spent,
    })

'''

c = pattern.sub(new_dashboard, c, count=1)

# Ongeza reorder view (kama haipo)
if "def reorder(" not in c:
    c = c.rstrip() + '''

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
'''

p.write_text(c, encoding="utf-8")
print("[OK] Dashboard view + reorder view updated")
