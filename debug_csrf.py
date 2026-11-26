import os
import re

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.conf import settings
from django.test import Client
from django.contrib.auth import get_user_model

User = get_user_model()

print("=" * 70)
print("CSRF DEEP DIAGNOSTIC")
print("=" * 70)

print("\n1. SETTINGS:")
print(f"   CSRF_TRUSTED_ORIGINS = {getattr(settings, 'CSRF_TRUSTED_ORIGINS', 'NOT SET')}")
print(f"   ALLOWED_HOSTS        = {settings.ALLOWED_HOSTS}")
print(f"   CSRF_COOKIE_SECURE   = {settings.CSRF_COOKIE_SECURE}")
print(f"   CSRF_COOKIE_SAMESITE = {settings.CSRF_COOKIE_SAMESITE}")
print(f"   SESSION_COOKIE_AGE   = {settings.SESSION_COOKIE_AGE}s ({settings.SESSION_COOKIE_AGE//3600}h)")

print("\n2. TEST LOGIN FLOW:")
c = Client(enforce_csrf_checks=True)
r = c.get("/login/")
print(f"   GET /login/ -> {r.status_code}")
if "csrftoken" in r.cookies:
    print(f"   [OK] CSRF cookie set: {r.cookies['csrftoken'].value[:10]}...")
else:
    print(f"   [FAIL] CSRF cookie MISSING")

html = r.content.decode()
match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html)
if match:
    csrf_token = match.group(1)
    print(f"   [OK] CSRF form token: {csrf_token[:10]}...")
else:
    print(f"   [FAIL] CSRF form token MISSING from login.html")
    csrf_token = ""

if csrf_token:
    r = c.post("/login/", {
        "username": "owner@demo.com",
        "password": "Password123!",
        "csrfmiddlewaretoken": csrf_token,
    })
    status_ok = "[OK]" if r.status_code == 302 else "[FAIL]"
    print(f"   POST /login/ -> {r.status_code} {status_ok}")

print("\n3. TEST ADMIN PAGE:")
admin = User.objects.filter(email="admin@mds.co.tz").first()
if admin:
    c2 = Client(enforce_csrf_checks=True)
    c2.force_login(admin)
    r = c2.get("/admin/auth/group/add/")
    status_ok = "[OK]" if r.status_code == 200 else "[FAIL]"
    print(f"   GET /admin/auth/group/add/ -> {r.status_code} {status_ok}")
    if r.status_code != 200:
        print(f"   ERROR: {r.content[:200]}")

print("\n4. TEST CUSTOMER ORDER PAGE:")
from core.models import TableQrToken
qr = TableQrToken.objects.first()
if qr:
    c3 = Client(enforce_csrf_checks=True)
    r = c3.get(f"/order/{qr.token}/")
    print(f"   GET /order/<qr>/ -> {r.status_code}")

print("\n" + "=" * 70)
print("Kama zote ni [OK], tatizo ni cookie ya browser. Futa cookies.")
print("=" * 70)