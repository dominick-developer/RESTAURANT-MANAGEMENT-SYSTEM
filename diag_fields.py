import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from core.models import CustomerAccount
from django.contrib.auth import authenticate

print("=" * 70)
print("CUSTOMERACCOUNT FIELD INSPECTION")
print("=" * 70)

# 1. Angalia fields zote
print("\n1. FIELDS ZOTE ZA CustomerAccount:")
for field in CustomerAccount._meta.get_fields():
    if not field.is_relation:  # Skip FK/M2M
        print(f"   {field.name:25} ({field.__class__.__name__})")

# 2. Account iliyopo
print("\n2. ACCOUNT ILIYOPO:")
acc = CustomerAccount.objects.first()
if acc:
    print(f"   id: {acc.id}")
    print(f"   username: '{getattr(acc, 'username', 'N/A')}' (blank={getattr(acc, 'username', None) == '' if hasattr(acc, 'username') else 'N/A'})")
    print(f"   phone: '{getattr(acc, 'phone', 'N/A')}'")
    print(f"   email: '{getattr(acc, 'email', 'N/A')}'")
    print(f"   full_name: '{getattr(acc, 'full_name', 'N/A')}'")
    print(f"   is_active: {getattr(acc, 'is_active', 'N/A')}")
    print(f"   has_usable_password: {acc.has_usable_password() if hasattr(acc, 'has_usable_password') else 'N/A'}")
else:
    print("   ⚠️  Hakuna account")

# 3. Test authenticate kwa njia mbalimbali
print("\n3. TEST AUTHENTICATE (tumia password ya mteja):")
if acc:
    # Weka password kwa test (tutarudisha baadaye)
    original_password = "TestPass123!"
    acc.set_password(original_password)
    acc.save()
    print(f"   (Tumeweka password ya test: {original_password})")
    
    # Test na phone
    print(f"\n   a) authenticate(username='{acc.phone}', password='{original_password}')")
    r = authenticate(username=acc.phone, password=original_password)
    print(f"      Result: {r}")
    
    # Test na phone na request
    from django.test import RequestFactory
    factory = RequestFactory()
    request = factory.post("/login/")
    print(f"\n   b) authenticate(request, username='{acc.phone}', ...)")
    r = authenticate(request, username=acc.phone, password=original_password)
    print(f"      Result: {r}")
    
    # Test na username field
    if hasattr(acc, 'username') and acc.username:
        print(f"\n   c) authenticate(username='{acc.username}', ...)")
        r = authenticate(username=acc.username, password=original_password)
        print(f"      Result: {r}")
    
    # Test na email
    if acc.email:
        print(f"\n   d) authenticate(username='{acc.email}', ...)")
        r = authenticate(username=acc.email, password=original_password)
        print(f"      Result: {r}")

# 4. Kagua kama `username` ni unique
print("\n4. USERNAME FIELD CONSTRAINT:")
username_field = CustomerAccount._meta.get_field("username")
print(f"   username.unique: {username_field.unique}")
print(f"   username.blank: {username_field.blank}")
print(f"   username.null: {username_field.null}")