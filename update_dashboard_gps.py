from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# Tafuta dashboards na replace data
pattern = re.compile(
    r'    restaurants_qs = Restaurant\.objects\.filter.*?    restaurants = restaurants_qs\[:20\]',
    re.DOTALL
)

new_block = '''    restaurants_qs = Restaurant.objects.filter(status="ACTIVE").select_related("settings").order_by("name")
    restaurants = list(restaurants_qs[:20])

    # Serialize restaurant GPS + delivery info kwa JS
    restaurants_geo = []
    for r in restaurants:
        s = getattr(r, "settings", None)
        restaurants_geo.append({
            "id": str(r.id),
            "name": r.name,
            "lat": float(r.latitude) if r.latitude else None,
            "lng": float(r.longitude) if r.longitude else None,
            "delivery_enabled": bool(s and s.delivery_enabled),
            "radius_km": float(s.delivery_radius_km) if s and s.delivery_radius_km else 0,
            "delivery_fee": float(s.delivery_fee) if s else 0,
            "url": f"/app/r/{r.id}/",
        })'''

c = pattern.sub(new_block, c, count=1)

# Ongeza restaurants_geo kwenye context (tafuta render ya mwisho ya dashboard)
# Tafuta return render(... "core/customer_app/dashboard.html" ...
pattern2 = re.compile(
    r'(return render\(request, "core/customer_app/dashboard\.html", \{)(.*?)(\n    \}\))',
    re.DOTALL
)

def add_geo(m):
    body = m.group(2)
    if "restaurants_geo" not in body:
        body = body + '\n        "restaurants_geo": restaurants_geo,'
    return m.group(1) + body + m.group(3)

c = pattern2.sub(add_geo, c, count=1)

p.write_text(c, encoding="utf-8")
print("[OK] Dashboard view: GPS + delivery data passed to context")
