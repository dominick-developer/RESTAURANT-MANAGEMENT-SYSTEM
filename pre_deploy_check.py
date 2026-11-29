"""
PRE-DEPLOY VERIFICATION - Inasoma tu, haibadilishi kitu.
"""
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.core.management import call_command
from io import StringIO
from pathlib import Path

print("=" * 70)
print("PRE-DEPLOY VERIFICATION")
print("=" * 70)

# 1. Django check
print("\n1. DJANGO CHECK:")
out = StringIO()
try:
    call_command("check", stdout=out, stderr=out)
    output = out.getvalue()
    if "issues" not in output.lower() and "error" not in output.lower():
        print("   [OK] Hakuna errors")
    else:
        print(f"   [WARN] {output[:200]}")
except SystemExit:
    print("   [FAIL] Django check ina errors")

# 2. Unapplied migrations?
print("\n2. MIGRATIONS:")
out = StringIO()
try:
    call_command("showmigrations", "core", stdout=out)
    unapplied = [l for l in out.getvalue().split("\n") if "[ ]" in l]
    if not unapplied:
        print("   [OK] Zote zimefanyika")
    else:
        print(f"   [WARN] {len(unapplied)} hazijafanyika - endesha 'python manage.py migrate'")
        for u in unapplied[:3]:
            print(f"        {u}")
except Exception as e:
    print(f"   [FAIL] {e}")

# 3. Files muhimu zipo?
print("\n3. DEPLOYMENT FILES:")
required = [
    "requirements.txt",
    "manage.py",
    "config/settings.py",
    "config/wsgi.py",
    ".gitignore",
    "Procfile",
    "runtime.txt",
    "render.yaml",
]
for f in required:
    if Path(f).exists():
        print(f"   [OK] {f}")
    else:
        print(f"   [MISSING] {f} - ongeza")

# 4. Features zako ziko?
print("\n4. FEATURES ZAKO:")
features = [
    ("Loyalty", "core/models.py", "LoyaltyAccount"),
    ("Customer Auth", "core/views_customer_auth.py", "customer_login"),
    ("Azampay", "core/models.py", "external_id"),
    ("PWA Subscriptions", "core/models.py", "PWASubscription"),
]
for name, file, marker in features:
    if Path(file).exists():
        content = Path(file).read_text(encoding="utf-8")
        if marker in content:
            print(f"   [OK] {name}")
        else:
            print(f"   [WARN] {name} - marker '{marker}' haipo kwenye {file}")
    else:
        print(f"   [MISSING] {file}")

# 5. Env vars za features zako
print("\n5. ENV VARS ZA FEATURES ZAKO (production):")
env_checks = [
    ("AZAMPAY_CLIENT_ID", "Azampay API client ID"),
    ("AZAMPAY_CLIENT_SECRET", "Azampay API secret"),
    ("AZAMPAY_ENV", "Azampay environment (sandbox/production)"),
    ("CLOUDINARY_URL", "Cloudinary (kama unatumia media storage)"),
]
for key, desc in env_checks:
    val = os.getenv(key)
    if val:
        print(f"   [SET]  {key} = {'***' + val[-4:] if len(val) > 4 else '***'}")
    else:
        print(f"   [NOT SET] {key} - {desc}")

print("\n" + "=" * 70)
print("HITIMISHO")
print("=" * 70)