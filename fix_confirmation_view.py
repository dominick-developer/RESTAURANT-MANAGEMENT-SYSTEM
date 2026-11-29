from pathlib import Path
p = Path("core/views_customer.py")
c = p.read_text(encoding="utf-8")

old = '''def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "core/order_confirmation.html", {"order": order})'''

new = '''def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    settings_obj = getattr(order.restaurant, "settings", None)
    return render(request, "core/order_confirmation.html", {
        "order": order,
        "promo_enabled": bool(settings_obj and getattr(settings_obj, "promo_banner_enabled", True)),
        "promo_heading": getattr(settings_obj, "promo_heading", "") if settings_obj else "MORE ORDERS. MORE REWARDS!",
        "promo_message": getattr(settings_obj, "promo_message", "") if settings_obj else "Install our app today and enjoy exclusive rewards every time you visit us.",
    })'''

if "promo_enabled" in c:
    print("[SKIP] View already updated")
elif old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] order_confirmation view updated with promo context")
else:
    print("[WARN] Pattern not matched - inspect manually")
