"""Ongeza kinga kwenye order_menu view dhidi ya 500."""
from pathlib import Path
import re

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")

# Tafuta def order_menu na ibadilishe
old_view = re.compile(r'def order_menu\(request, token\):.*?return render\(request, "core/order_menu.html", \{.*?\}\)', re.DOTALL)

new_view = '''def order_menu(request, token):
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
    })'''

if old_view.search(c):
    c = old_view.sub(new_view, c)
    p.write_text(c, encoding="utf-8")
    print("[OK] order_menu view updated with defensive try/except blocks")
else:
    print("[WARN] Pattern haikupatikana. Angalia core/views.py")
