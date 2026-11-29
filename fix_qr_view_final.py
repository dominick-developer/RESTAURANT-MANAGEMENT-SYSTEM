from pathlib import Path
import re
p = Path("core/views.py")
c = p.read_text(encoding="utf-8")

new_view = '''def order_menu(request, token):
    from .models import RestaurantSettings
    try:
        table = _get_table_by_token(token)
    except Exception:
        table = None

    if not table:
        return render(request, "core/invalid_qr.html", status=404)

    restaurant = table.restaurant
    try:
        RestaurantSettings.objects.get_or_create(restaurant=restaurant)
    except Exception:
        pass

    categories = []
    try:
        categories = restaurant.categories.prefetch_related("items__variants").filter(items__active=True, items__availability="AVAILABLE").distinct()
    except Exception:
        pass

    cart = request.session.get(f"cart_{token}", {})
    if not isinstance(cart, dict): cart = {}

    return render(request, "core/order_menu.html", {
        "restaurant": restaurant, "table": table, "categories": categories, "cart": cart,
    })'''

# Badilisha view yote ya order_menu
c = re.sub(r'def order_menu\(request, token\):.*?return render\(request, "core/order_menu.html", \{.*?\}\)', new_view, c, flags=re.DOTALL)
p.write_text(c, encoding="utf-8")
print("[OK] order_menu view imeimarishwa dhidi ya 500")
