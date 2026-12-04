from pathlib import Path
p = Path("templates/core/customer_app/dashboard.html")
c = p.read_text(encoding="utf-8")

if "{% load dict_filters %}" in c:
    print("[SKIP] Already loaded")
else:
    # Ongeza baada ya {% load static %}
    if "{% load static %}" in c:
        c = c.replace("{% load static %}", "{% load static %}\n{% load dict_filters %}", 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] dict_filters loaded in dashboard.html")
    else:
        print("[WARN] {% load static %} not found")
