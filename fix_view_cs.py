from pathlib import Path
import re

p = Path("core/views_customer.py")
c = p.read_text(encoding="utf-8")

# Tafuta order_confirmation yoyote na ibadilishe
pattern = re.compile(
    r'def order_confirmation\(request, order_id\):.*?(?=\ndef |\Z)',
    re.DOTALL
)

new_view = '''def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    try:
        settings_obj = order.restaurant.settings
    except Exception:
        settings_obj = None

    # Tafuta customer_session: kwanza kwenye order, kisha session
    customer_session = getattr(order, "customer_session", None)
    if not customer_session and order.session:
        customer_session = order.session.customer_sessions.first()

    return render(request, "core/order_confirmation.html", {
        "order": order,
        "customer_session": customer_session,
        "promo_enabled": True,
        "promo_heading": getattr(settings_obj, "promo_heading", None) or "MORE ORDERS. MORE REWARDS!",
        "promo_message": getattr(settings_obj, "promo_message", None) or "Install our app today and enjoy exclusive rewards every time you visit us.",
    })

'''

c2 = pattern.sub(new_view, c, count=1)
if c2 != c:
    p.write_text(c2, encoding="utf-8")
    print("[OK] order_confirmation view: passes customer_session + promo")
else:
    print("[WARN] order_confirmation not found - check manually")
