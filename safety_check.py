"""
SAFETY CHECK - Inasoma tu, haibadilishi kitu.
Inatuambia features gani zinafanya kazi na zipi zinahitaji fix.
"""
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

print("=" * 70)
print("SAFETY CHECK - FEATURES ZAKO")
print("=" * 70)

# ═══ 1. Models zilizotajwa ═══
print("\n1. MODELS MPYA:")
try:
    from core.models import LoyaltyAccount, LoyaltyTransaction, PWASubscription, CustomerAccount
    for model in [LoyaltyAccount, LoyaltyTransaction, PWASubscription, CustomerAccount]:
        count = model.objects.count()
        print(f"   [OK] {model.__name__:25} ({count} records)")
except ImportError as e:
    print(f"   [FAIL] {e}")

# ═══ 2. Migrations zote zimefanyika? ═══
print("\n2. MIGRATIONS:")
from django.core.management import call_command
from io import StringIO
out = StringIO()
try:
    call_command("showmigrations", "core", stdout=out)
    output = out.getvalue()
    unapplied = [l for l in output.split("\n") if "[ ]" in l]
    if not unapplied:
        print("   [OK] Migrations zote zimefanyika")
    else:
        print(f"   [WARN] Migrations {len(unapplied)} hazijafanyika:")
        for u in unapplied[:5]:
            print(f"      {u}")
except Exception as e:
    print(f"   [FAIL] {e}")

# ═══ 3. Views zipo? ═══
print("\n3. VIEWS:")
try:
    from core import views_customer_auth
    print("   [OK] views_customer_auth.py ipo")
    views = [v for v in dir(views_customer_auth) if not v.startswith("_") and callable(getattr(views_customer_auth, v))]
    for v in views:
        if v not in ["render", "redirect", "login", "logout", "get_object_or_404", "messages", "login_required"]:
            print(f"      - {v}")
except ImportError as e:
    print(f"   [FAIL] {e}")

# ═══ 4. Templates zipo? ═══
print("\n4. TEMPLATES:")
import glob
templates = [
    "templates/core/customer/login.html",
    "templates/core/customer/register.html",
    "templates/core/customer/profile.html",
]
for t in templates:
    if os.path.exists(t):
        print(f"   [OK] {t}")
    else:
        print(f"   [MISSING] {t}")

# ═══ 5. URLs zipo? ═══
print("\n5. URLS MUHIMU:")
from django.urls import resolve
from django.test import Client
test_urls = [
    "/customer/login/",
    "/customer/register/",
    "/customer/profile/",
]
for u in test_urls:
    try:
        match = resolve(u)
        print(f"   [OK] {u:30} -> {match.func.__name__}")
    except Exception:
        print(f"   [MISSING] {u}")

# ═══ 6. Azampay callback ═══
print("\n6. PAYMENT:")
try:
    match = resolve("/azampay/callback/")
    print(f"   [OK] /azampay/callback/ -> {match.func.__name__}")
except Exception:
    print(f"   [MISSING] /azampay/callback/")

# ═══ 7. Rate limit installed? ═══
print("\n7. DEPENDENCIES:")
try:
    import ratelimit
    print(f"   [OK] ratelimit (django-ratelimit)")
except ImportError:
    print(f"   [MISSING] ratelimit - install: pip install django-ratelimit")

# ═══ 8. Django check ═══
print("\n8. DJANGO CHECK:")
from django.core.management import call_command
from io import StringIO
out = StringIO()
try:
    call_command("check", stdout=out, stderr=out)
    check_output = out.getvalue()
    if "issues" in check_output.lower() or "error" in check_output.lower():
        print(f"   [WARN] Angalia:")
        for line in check_output.split("\n")[:5]:
            print(f"      {line}")
    else:
        print("   [OK] Hakuna errors")
except SystemExit:
    print(f"   [WARN] Django check ina issues - angalia manually")

print("\n" + "=" * 70)
print("HITIMISHO")
print("=" * 70)