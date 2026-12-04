from pathlib import Path
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

print("=" * 70)
print("CUSTOMER DASHBOARD DIAGNOSTIC")
print("=" * 70)

# 1. Tafuta templates za customer
print("\n1. TEMPLATES ZA CUSTOMER:")
for f in Path("templates").rglob("*customer*"):
    print(f"   {f}")

# 2. Tafuta views za customer
print("\n2. VIEWS ZA CUSTOMER:")
for f in Path("core").glob("*customer*.py"):
    print(f"   {f}")

# 3. Tafuta URL za customer
print("\n3. URLs ZA CUSTOMER:")
from core import urls
for p in urls.urlpatterns:
    pattern = str(p.pattern)
    if "customer" in pattern.lower() or "profile" in pattern.lower():
        name = getattr(p, "name", "?")
        print(f"   /{pattern}  ->  {name}")

# 4. Kagua kama dashboard ipo
print("\n4. TEMPLATE DASHBOARD:")
dashboard_candidates = [
    "templates/core/customer/dashboard.html",
    "templates/customer/dashboard.html",
    "templates/core/customer_dashboard.html",
]
for c in dashboard_candidates:
    if Path(c).exists():
        print(f"   ✅ {c} ipo")
    else:
        print(f"   ❌ {c} haipo")

# 5. Settings view kwa customer
print("\n5. SETTINGS VIEW KWA CUSTOMER:")
try:
    from core import views_customer_auth
    funcs = [n for n in dir(views_customer_auth) if not n.startswith("_")]
    for f in funcs:
        print(f"   {f}")
except ImportError:
    print("   views_customer_auth.py haipo")