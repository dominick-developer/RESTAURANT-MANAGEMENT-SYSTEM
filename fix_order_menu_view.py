"""Rekebisha order_menu view iwe imara dhidi ya 500 errors."""
from pathlib import Path
import re

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")

old_view = re.compile(
    r'def order_menu\(request, token\):\n'
    r'    table = _get_table_by_token\(token\)\n'
    r'    if not table:\n'
    r'        return render\(request, "core/invalid_qr.html", status=404\)\n'
    r'\n'
    r'    restaurant = table.restaurant\n'
    r'    categories = restaurant.categories.prefetch_related\(\n'
    r'        "items__variants"\n'
    r'    \).filter\(items__active=True, items__availability="AVAILABLE"\).distinct\(\)\n'
    r'\n'
    r'    cart = request.session.get\(f"cart_\{token\}", \{\}\)\n'
    r'    return render\(request, "core/order_menu.html", \{\n'
    r'        "restaurant": restaurant, "table": table, "categories": categories, "cart": cart,\n'
    r'    \}\)'
)

new_view = '''def order_menu(request, token):
    table = _get_table_by_token(token)
    if not table:
        return render(request, "core/invalid_qr.html", status=404)

    restaurant = table.restaurant
    
    # Defensive: kama settings hazipo, zitengenezwe
    from .models import RestaurantSettings
    RestaurantSettings.objects.get_or_create(restaurant=restaurant)

    categories = restaurant.categories.prefetch_related(
        "items__variants"
    ).filter(items__active=True, items__availability="AVAILABLE").distinct()

    # Defensive: Hakikisha cart ni dictionary
    cart = request.session.get(f"cart_{token}", {})
    if not isinstance(cart, dict):
        cart = {}

    return render(request, "core/order_menu.html", {
        "restaurant": restaurant, "table": table, "categories": categories, "cart": cart,
    })'''

if old_view.search(c):
    c = old_view.sub(new_view, c)
    p.write_text(c, encoding="utf-8")
    print("[OK] order_menu view updated with defensive checks")
else:
    print("[WARN] order_menu pattern not found. Check core/views.py manually around line 160.")
