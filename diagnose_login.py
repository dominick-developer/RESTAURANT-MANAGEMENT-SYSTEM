import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from core.models import Employee
from django.conf import settings

print("=" * 60)
print("1. CONTEXT PROCESSOR")
print("=" * 60)
procs = settings.TEMPLATES[0]["OPTIONS"]["context_processors"]
has_role = any("user_role" in p for p in procs)
print(f"  user_role registered: {has_role}")
if not has_role:
    print("  ⚠️  ONGEZA: 'core.context_processors.user_role' kwenye settings.py")

print("\n" + "=" * 60)
print("2. LOGIN_REDIRECT_URL")
print("=" * 60)
print(f"  LOGIN_URL: {settings.LOGIN_URL}")
print(f"  LOGIN_REDIRECT_URL: {settings.LOGIN_REDIRECT_URL}")

print("\n" + "=" * 60)
print("3. MANAGER USER + EMPLOYEE")
print("=" * 60)
User = get_user_model()
try:
    mgr = User.objects.get(email="manager@demo.com")
    print(f"  Found: {mgr.email}")
    print(f"  is_platform_admin: {mgr.is_platform_admin}")
    try:
        emp = mgr.employee
        print(f"  Employee.role: {emp.role}")
        print(f"  Restaurant: {emp.restaurant.name}")
    except Employee.DoesNotExist:
        print(f"  ❌ NO EMPLOYEE RECORD — user_role itakuwa None!")
        print(f"  ⚠️  Sidebar haitaonyesha kitu — mfumo utaonekana kama haina menu")
except User.DoesNotExist:
    print(f"  ❌ manager@demo.com HAIPO!")

print("\n" + "=" * 60)
print("4. DEMO USERS WOTE")
print("=" * 60)
for u in User.objects.filter(email__endswith="@demo.com").order_by("email"):
    try:
        emp = u.employee
        print(f"  {u.email:30s} role={emp.role:15s} platform_admin={u.is_platform_admin}")
    except Employee.DoesNotExist:
        print(f"  {u.email:30s} ❌ NO EMPLOYEE")
