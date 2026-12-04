import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from core.models import CustomerAccount

print("=" * 70)
print("DIAGNOSTIC: Authentication Backend")
print("=" * 70)

# 1. AUTH_USER_MODEL
print(f"\n1. AUTH_USER_MODEL: {settings.AUTH_USER_MODEL}")

# 2. AUTHENTICATION_BACKENDS
print(f"\n2. AUTHENTICATION_BACKENDS:")
for b in settings.AUTHENTICATION_BACKENDS:
    print(f"   - {b}")
    # Try to import
    try:
        module_path, class_name = b.rsplit(".", 1)
        import importlib
        mod = importlib.import_module(module_path)
        cls = getattr(mod, class_name, None)
        if cls:
            print(f"     ✅ Class ipo")
        else:
            print(f"     ❌ Class {class_name} haipo kwenye module")
    except Exception as e:
        print(f"     ❌ Import error: {e}")

# 3. CustomerAccount model
print(f"\n3. CUSTOMERACCOUNT:")
print(f"   - Has is_authenticated: {hasattr(CustomerAccount, 'is_authenticated')}")
print(f"   - USERNAME_FIELD: {getattr(CustomerAccount, 'USERNAME_FIELD', '❌ HAIPO')}")
print(f"   - REQUIRED_FIELDS: {getattr(CustomerAccount, 'REQUIRED_FIELDS', '❌ HAIPO')}")
print(f"   - is_active: {getattr(CustomerAccount, 'is_active', '❌ HAIPO')}")
print(f"   - Has check_password: {hasattr(CustomerAccount, 'check_password')}")
print(f"   - Has set_password: {hasattr(CustomerAccount, 'set_password')}")

# 4. Parent class
print(f"\n4. PARENT CLASS:")
print(f"   - {CustomerAccount.__mro__}")

# 5. Accounts
print(f"\n5. RECORDS:")
print(f"   - Total: {CustomerAccount.objects.count()}")
for acc in CustomerAccount.objects.all()[:3]:
    print(f"   - {acc.phone or acc.email or 'no-phone'}")
    print(f"     - has_usable_password: {acc.has_usable_password() if hasattr(acc, 'has_usable_password') else 'N/A'}")
    print(f"     - is_active: {getattr(acc, 'is_active', 'N/A')}")

# 6. Test authentication
print(f"\n6. AUTHENTICATE TEST:")
if CustomerAccount.objects.exists():
    acc = CustomerAccount.objects.first()
    print(f"   Testing with: {acc.phone or acc.email}")
    for pwd in ["Password123!", "password123", "test123", "demo123", "123456"]:
        result = authenticate(username=acc.phone or acc.email, password=pwd)
        if result:
            print(f"   ✅ Password '{pwd}' INAFANYA KAZI")
            break
    else:
        print(f"   ⚠️  Hakuna password ya kawaida ilifanya kazi")
        print(f"   (Password ni ya mteja - sio kosa)")
else:
    print(f"   ⚠️  Hakuna accounts")