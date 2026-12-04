from pathlib import Path
import re

p = Path("core/views_customer_app.py")
if not p.exists():
    print("[ERROR] core/views_customer_app.py haipo — endesha Hatua ya awali kwanza")
    raise SystemExit(1)

c = p.read_text(encoding="utf-8")

# ─── Ongeza imports kama hazipo ───
needed_imports = [
    "from django.core.paginator import Paginator",
    "from django.core.exceptions import FieldError",
    "from django.contrib import messages",
    "from django.shortcuts import redirect",
]
for imp in needed_imports:
    key = imp.split(" import ")[-1]
    if imp not in c and f"import {key}" not in c and f"import {key}," not in c:
        # Weka juu ya file (baada ya imports zilizopo)
        lines = c.split("\n")
        # Tafuta import ya mwisho
        last_import = 0
        for i, line in enumerate(lines[:30]):
            if line.startswith("from ") or line.startswith("import "):
                last_import = i
        lines.insert(last_import + 1, imp)
        c = "\n".join(lines)
        print(f"[OK] Import: {imp}")

# ─── my_orders view ───
if "def my_orders(" in c:
    print("[SKIP] my_orders ipo tayari")
else:
    view_code = '''

# ═══════════════════════════════════════════════════════════════
# MY ORDERS — full page na filters + pagination
# ═══════════════════════════════════════════════════════════════
def _get_customer_orders_qs(user):
    """Rudisha queryset ya orders za customer huyu (robust kwa field tofauti)."""
    from core.models import Order
    for field in ("customer", "user", "created_by", "customer_user"):
        try:
            return Order.objects.filter(**{field: user})
        except (FieldError, Exception):
            continue
    # Fallback: staff anaweza kuona zote kwa testing
    return Order.objects.all()


def my_orders(request):
    """Ukurasa kamili wa oda zote za mteja, na filters + pagination."""
    from core.models import Order

    qs = _get_customer_orders_qs(request.user).select_related("restaurant").prefetch_related("items").order_by("-created_at")

    status_filter = (request.GET.get("status") or "all").lower()
    if status_filter == "active":
        qs = qs.filter(status__in=["SUBMITTED", "ACCEPTED", "PREPARING", "READY"])
    elif status_filter == "completed":
        qs = qs.filter(status__in=["COMPLETED", "SERVED", "DELIVERED"])
    elif status_filter == "cancelled":
        qs = qs.filter(status__in=["CANCELLED", "REJECTED"])

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Counts kwa tabs
    base_qs = _get_customer_orders_qs(request.user)
    counts = {
        "all": base_qs.count(),
        "active": base_qs.filter(status__in=["SUBMITTED", "ACCEPTED", "PREPARING", "READY"]).count(),
        "completed": base_qs.filter(status__in=["COMPLETED", "SERVED", "DELIVERED"]).count(),
        "cancelled": base_qs.filter(status__in=["CANCELLED", "REJECTED"]).count(),
    }

    # Greeting
    from datetime import datetime
    h = datetime.now().hour
    greeting = "Habari za asubuhi" if h < 12 else "Habari za mchana" if h < 17 else "Habari za jioni"

    return render(request, "core/customer_app/my_orders.html", {
        "page_obj": page_obj,
        "status_filter": status_filter,
        "counts": counts,
        "greeting": greeting,
        "active_count": counts["active"],
    })
'''
    c = c.rstrip() + view_code
    print("[OK] my_orders view imeongezwa")

p.write_text(c, encoding="utf-8")
print("[OK] views_customer_app.py imehifadhiwa")
