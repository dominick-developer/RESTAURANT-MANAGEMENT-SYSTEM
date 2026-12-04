from pathlib import Path

p = Path("templates/_sidebar.html")
c = p.read_text(encoding="utf-8")
orig = c

# Ramani ya mabadiliko: (jina la zamani, jina jipya)
FIXES = [
    ("devices", "devices_view"),
    ("employees", "employees_view"),
    ("expenses", "expenses_view"),
    ("logout_view", "logout"),
    ("purchase_orders", "purchase_orders_view"),
    ("recipes", "recipes_view"),
    ("suppliers", "suppliers_view"),
]

for old, new in FIXES:
    # Badilisha {% url 'old' %} -> {% url 'new' %}
    if f"url '{old}'" in c:
        c = c.replace(f"url '{old}'", f"url '{new}'")
        print(f"[OK] '{old}' -> '{new}'")
    elif f'url "{old}"' in c:
        c = c.replace(f'url "{old}"', f'url "{new}"')
        print(f"[OK] '{old}' -> '{new}'")
    else:
        print(f"[SKIP] '{old}' haipo (labda imeshabadilishwa)")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("\n[OK] _sidebar.html imehifadhiwa")
else:
    print("\n[SKIP] Hakuna mabadiliko")
