import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model, authenticate
from core.models import Restaurant, RestaurantSettings, Employee, TableQrToken, DiningArea, RestaurantTable, KitchenStation, MenuCategory, MenuItem

User = get_user_model()
PASSWORD = "Password123!"

print("═" * 60)
print("🔐 VERIFY & FIX LOGIN CREDENTIALS")
print("═" * 60)

# ── 1. Hakikisha platform admin ──
admin, created = User.objects.get_or_create(
    email="admin@mds.co.tz",
    defaults={"full_name": "Platform Admin", "is_staff": True, "is_superuser": True, "is_platform_admin": True},
)
admin.set_password(PASSWORD)
admin.is_staff = True
admin.is_superuser = True
admin.is_platform_admin = True
admin.is_active = True
admin.save()
print(f"{'✅ Created' if created else '🔧 Fixed '}: admin@mds.co.tz")

# ── 2. Hakikisha restaurant ──
restaurant = Restaurant.objects.first()
if not restaurant:
    restaurant = Restaurant.objects.create(
        name="MDS Demo Restaurant", category="RESTAURANT",
        description="Mkahawa wa majaribio",
        address="Ali Hassan Mwinyi Rd", region="Dar es Salaam", district="Kinondoni",
        phone="+255700000000", email="demo@mds.co.tz",
    )
    print(f"✅ Created Restaurant: {restaurant.name}")

RestaurantSettings.objects.get_or_create(restaurant=restaurant)

# ── 3. Hakikisha staff wote ──
STAFF = [
    ("owner@demo.com",   "Owner Demo",   "OWNER"),
    ("manager@demo.com", "Manager Demo", "MANAGER"),
    ("waiter@demo.com",  "Waiter Demo",  "WAITER"),
    ("chef@demo.com",    "Chef Demo",    "CHEF"),
    ("cashier@demo.com", "Cashier Demo", "CASHIER"),
]

print("\n── STAFF ──")
for email, full_name, role in STAFF:
    user, created = User.objects.get_or_create(
        email=email,
        defaults={"full_name": full_name},
    )
    user.full_name = full_name
    user.is_active = True
    user.set_password(PASSWORD)
    user.save()

    emp, emp_created = Employee.objects.get_or_create(
        user=user,
        defaults={"restaurant": restaurant, "role": role},
    )
    if not emp_created:
        emp.restaurant = restaurant
        emp.role = role
        emp.status = "ACTIVE"
        emp.save()

    status = "✅ Created" if created else "🔧 Fixed  "
    print(f"{status}: {email:22} → {full_name} ({role})")

# ── 4. Hakikisha kitchen stations ──
if not KitchenStation.objects.filter(restaurant=restaurant).exists():
    KitchenStation.objects.create(restaurant=restaurant, name="Main Kitchen")
    KitchenStation.objects.create(restaurant=restaurant, name="Beverages")
    print("\n✅ Kitchen stations zimeundwa")

# ── 5. Hakikisha dining areas + tables + QR ──
if not RestaurantTable.objects.filter(restaurant=restaurant).exists():
    main = DiningArea.objects.create(restaurant=restaurant, name="Main Dining")
    outdoor = DiningArea.objects.create(restaurant=restaurant, name="Outdoor")
    for area, label, cap in [
        (main, "Table 01", 4), (main, "Table 02", 4),
        (main, "Table 03", 2), (main, "Table 04", 6),
        (outdoor, "Table 05", 4), (outdoor, "Table 06", 4),
    ]:
        t = RestaurantTable.objects.create(restaurant=restaurant, area=area, label=label, capacity=cap)
        TableQrToken.objects.create(table=t)
    print("✅ Tables 6 zimeundwa na QR")

# ── 6. TEST ya authenticate() kwa kila user ──
print("\n── LOGIN TEST (Django authenticate) ──")
all_ok = True
for email, _name, role in STAFF:
    result = authenticate(username=email, password=PASSWORD)
    if result is not None and result.email == email:
        print(f"✅ PASS: {email:22} ({role})")
    else:
        print(f"❌ FAIL: {email:22} ({role})")
        all_ok = False

# Test admin
result = authenticate(username="admin@mds.co.tz", password=PASSWORD)
if result and result.is_platform_admin:
    print(f"✅ PASS: admin@mds.co.tz         (PLATFORM ADMIN)")
else:
    print(f"❌ FAIL: admin@mds.co.tz")
    all_ok = False

print("\n" + "═" * 60)
if all_ok:
    print("🎉 CREDENTIALS ZOTE NI SAHIHI – unaweza kuingia!")
else:
    print("⚠️  Kuna shida – angalia logs juu")
print("═" * 60)
print(f"\n📋 Login credentials (zote password: {PASSWORD})\n")
print("   admin@mds.co.tz    → /admin/ (Django Admin)")
print("   owner@demo.com     → /dashboard/ (Owner)")
print("   manager@demo.com   → /dashboard/ (Manager)")
print("   waiter@demo.com    → /waiter/")
print("   chef@demo.com      → /kds/")
print("   cashier@demo.com   → /cashier/ na /shift/")
print("\n🏪 Restaurant:", restaurant.name)
print(f"🌐 Public menu: http://127.0.0.1:8000/m/{restaurant.id}/")
print("\n📱 QR tokens (fungua moja):")
for qr in TableQrToken.objects.select_related("table")[:6]:
    print(f"   {qr.table.label}: http://127.0.0.1:8000/order/{qr.token}/")