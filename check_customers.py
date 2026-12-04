import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from core.models import CustomerAccount
from django.utils import timezone

print("=" * 80)
print("CUSTOMER ACCOUNTS – ORODHA KAMILI")
print("=" * 80)

total = CustomerAccount.objects.count()
active = CustomerAccount.objects.filter(is_active=True).count()
verified = CustomerAccount.objects.filter(is_verified=True).count()

print(f"\n📊 MUHTASARI:")
print(f"   Jumla ya customers:        {total}")
print(f"   Active:                    {active}")
print(f"   Verified:                  {verified}")
print(f"   Unverified:                {total - verified}")

if total == 0:
    print("\n⚠️  Hakuna customer yeyote aliyejisajili bado.")
    print("   Customer wa kwanza anaweza kujisajili kwa: /signup/customer/")
    exit(0)

print("\n" + "=" * 80)
print("📋 ORODHA YA CUSTOMERS:")
print("=" * 80)

for i, acc in enumerate(CustomerAccount.objects.all().order_by("-created_at"), 1):
    print(f"\n{i}. {acc.full_name or '(no name)'}")
    print(f"   ├─ Username:  {acc.username or '(none)'}")
    print(f"   ├─ Phone:     {acc.phone or '(none)'}")
    print(f"   ├─ Email:     {acc.email or '(none)'}")
    print(f"   ├─ Language:  {acc.language or 'sw'}")
    print(f"   ├─ Active:    {'✅' if acc.is_active else '❌'}")
    print(f"   ├─ Verified:  {'✅' if acc.is_verified else '❌'}")
    print(f"   ├─ Password:  {'✅ set' if acc.has_usable_password() else '❌ NOT set'}")
    print(f"   ├─ Last login: {acc.last_login.strftime('%Y-%m-%d %H:%M') if acc.last_login else '(never)'}")
    print(f"   └─ Created:   {acc.created_at.strftime('%Y-%m-%d %H:%M')}")

# Onyesha orders za kila customer
print("\n" + "=" * 80)
print("📦 ORDERS ZA CUSTOMERS:")
print("=" * 80)

from core.models import Order

total_orders = 0
for acc in CustomerAccount.objects.all():
    # Tafuta orders kwa phone ya customer
    orders = Order.objects.filter(customer_phone=acc.phone).order_by("-created_at")
    count = orders.count()
    total_orders += count
    
    if count > 0:
        print(f"\n👤 {acc.full_name} ({acc.phone}):")
        print(f"   Orders: {count}")
        total_spent = sum(float(o.total_amount) for o in orders if o.payment_status == "PAID")
        print(f"   Total spent: TZS {total_spent:,.0f}")
        print(f"   Last order: {orders.first().created_at.strftime('%Y-%m-%d %H:%M')}")
    else:
        print(f"\n👤 {acc.full_name} ({acc.phone}):")
        print(f"   Hakuna orders bado")

print(f"\n📊 Jumla ya orders zote: {total_orders}")

# Onyesha loyalty points
print("\n" + "=" * 80)
print("💎 LOYALTY POINTS:")
print("=" * 80)

try:
    from core.models import LoyaltyAccount
    loyalty_count = LoyaltyAccount.objects.count()
    if loyalty_count > 0:
        for la in LoyaltyAccount.objects.all()[:10]:
            print(f"   {la.customer.phone if hasattr(la, 'customer') else '?'}: {la.points} points")
    else:
        print("   Hakuna loyalty accounts bado")
except Exception as e:
    print(f"   ⚠️  Loyalty model haipatikani: {e}")

print("\n" + "=" * 80)