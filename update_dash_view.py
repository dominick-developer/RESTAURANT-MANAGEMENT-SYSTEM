import re

path = "core/views.py"
content = open(path, encoding="utf-8").read()

old = '''@login_required
def dashboard(request):
    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return HttpResponseForbidden("Huna restaurant.")

    today = timezone.now().date()
    orders_today = Order.objects.filter(restaurant=restaurant, created_at__date=today)
    stats = {
        "today_sales": orders_today.filter(payment_status="PAID").aggregate(s=Sum("total_amount"))["s"] or 0,
        "today_orders": orders_today.count(),
        "pending": orders_today.filter(status__in=["SUBMITTED", "PREPARING", "READY"]).count(),
        "completed": orders_today.filter(status="COMPLETED").count(),
        "tables_total": restaurant.tables.count(),
        "tables_occupied": restaurant.tables.filter(status="OCCUPIED").count(),
    }
    recent_orders = orders_today.order_by("-created_at")[:10]
    return render(request, "core/dashboard.html", {
        "restaurant": restaurant, "stats": stats, "recent_orders": recent_orders,
    })'''

new = '''@login_required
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
    })'''

if old in content:
    content = content.replace(old, new)
    open(path, "w", encoding="utf-8").write(content)
    print("OK: dashboard view updated")
else:
    print("SKIP: dashboard view unchanged (tayari imesasishwa au haipatikani)")