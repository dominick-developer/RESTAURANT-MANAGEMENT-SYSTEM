import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from core.models import Employee, Restaurant

User = get_user_model()
r = Restaurant.objects.filter(name="MDS Demo Restaurant").first()
if not r:
    r = Restaurant.objects.first()

if not r:
    print("[ERR] Hakuna restaurant — seed inahitajika")
    raise SystemExit(1)

# Ramani ya role kwa kila email
ROLES = {
    "owner@demo.com": "OWNER",
    "manager@demo.com": "MANAGER",
    "waiter@demo.com": "WAITER",
    "chef@demo.com": "CHEF",
    "cashier@demo.com": "CASHIER",
    "store@demo.com": "STOREKEEPER",
    "accountant@demo.com": "ACCOUNTANT",
    "reception@demo.com": "RECEPTIONIST",
}

created = 0
for email, role in ROLES.items():
    u = User.objects.filter(email=email).first()
    if not u:
        print(f"[MISS] User {email} haipo — seed_demo inahitajika")
        continue
    emp, is_new = Employee.objects.get_or_create(
        user=u,
        defaults={"restaurant": r, "role": role, "status": "ACTIVE"},
    )
    if is_new:
        created += 1
        print(f"[OK] Created Employee: {email} -> {role}")
    else:
        # Sasisha role kama imebadilika
        if emp.role != role:
            emp.role = role
            emp.restaurant = r
            emp.save()
            print(f"[FIX] Updated role: {email} -> {role}")
        else:
            print(f"[SKIP] {email} already has Employee ({emp.role})")

print(f"\n[OK] {created} employees created")
