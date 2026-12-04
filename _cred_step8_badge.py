from pathlib import Path

# Update dashboard view to pass credibility
p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

if "credibility_map" not in c:
    # Ongeza baada ya restaurants = list(...)
    old = '    restaurants = list(restaurants_qs[:20])'
    new = '''    restaurants = list(restaurants_qs[:20])

    # Credibility badges kwa kila restaurant
    from .models import RestaurantCredibility
    credibility_map = {
        c.restaurant_id: c
        for c in RestaurantCredibility.objects.filter(
            restaurant__in=restaurants
        ).select_related("restaurant")
    }'''
    
    if old in c:
        c = c.replace(old, new, 1)
        # Ongeza kwenye context (tafuta context map)
        if '"restaurants_geo": restaurants_geo,' in c:
            c = c.replace(
                '"restaurants_geo": restaurants_geo,',
                '"restaurants_geo": restaurants_geo,\n        "credibility_map": credibility_map,',
                1,
            )
        p.write_text(c, encoding="utf-8")
        print("[OK] credibility_map passed to dashboard context")
    else:
        print("[WARN] Anchor not found")
else:
    print("[SKIP] credibility_map already in view")
