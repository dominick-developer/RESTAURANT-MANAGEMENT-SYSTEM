import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from core.models import CustomerAccount

# Taarifa za Juma
PHONE = "+255712345678"
USERNAME = "juma"
PASSWORD = "12345678"
FULL_NAME = "Juma"
EMAIL = "juma@example.com"

print("=" * 70)
print("KUUNDA TEST USER: JUMA")
print("=" * 70)

# Kagua kama tayari ipo
existing = CustomerAccount.objects.filter(phone=PHONE).first()
if existing:
    print(f"\n⚠️  Customer {PHONE} tayari ipo:")
    print(f"   Username: {existing.username}")
    print(f"   Name:     {existing.full_name}")
    print(f"\n🔧 Tunabadilisha password kuwa '{PASSWORD}'...")
    existing.set_password(PASSWORD)
    existing.full_name = FULL_NAME
    existing.username = USERNAME
    existing.is_active = True
    existing.save()
    print(f"✅ Password imebadilishwa")
    acc = existing
else:
    # Unda mpya
    print(f"\n📝 Tunaunda customer mpya...")
    acc = CustomerAccount(
        phone=PHONE,
        username=USERNAME,
        full_name=FULL_NAME,
        email=EMAIL,
        language="sw",
        is_active=True,
        is_verified=True,
    )
    acc.set_password(PASSWORD)
    acc.save()
    print(f"✅ Customer imeundwa")

# Verify
print("\n" + "=" * 70)
print("TAARIFA ZA JUMA:")
print("=" * 70)
print(f"   📱 Phone:    {acc.phone}")
print(f"   👤 Username: {acc.username}")
print(f"   📛 Jina:     {acc.full_name}")
print(f"   📧 Email:    {acc.email}")
print(f"   🔑 Password: {PASSWORD}")
print(f"   ✅ Active:   {acc.is_active}")
print(f"   ✅ Verified: {acc.is_verified}")

# Test authenticate
from django.contrib.auth import authenticate
print("\n" + "=" * 70)
print("TEST AUTHENTICATION:")
print("=" * 70)

# Test kwa phone
result1 = authenticate(username=PHONE, password=PASSWORD)
print(f"   authenticate(phone='{PHONE}') → {result1}")

# Test kwa username
result2 = authenticate(username=USERNAME, password=PASSWORD)
print(f"   authenticate(username='{USERNAME}') → {result2}")

if result1 and result2:
    print(f"\n✅ LOGIN INAFANYA KAZI KWA NJIA ZOTE MBILI!")
else:
    print(f"\n⚠️  Kuna tatizo - angalia backend")

# Show login instructions
print("\n" + "=" * 70)
print("🔐 JINSI YA KU-LOGIN:")
print("=" * 70)
print(f"   URL:      http://127.0.0.1:8000/customer/login/")
print(f"   Namba:    {PHONE}")
print(f"   AU:       {USERNAME}")
print(f"   Password: {PASSWORD}")
print("\n" + "=" * 70)