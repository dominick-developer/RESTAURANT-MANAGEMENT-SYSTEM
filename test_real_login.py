import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.test import Client
from core.models import CustomerAccount

print("=" * 70)
print("TEST LOGIN KAMA BROWSER (localhost)")
print("=" * 70)

acc = CustomerAccount.objects.first()
if not acc:
    print("❌ Hakuna account")
    exit(1)

PASSWORD = "TestPass123!"
acc.set_password(PASSWORD)
acc.save()
print(f"Account: {acc.phone} / {acc.username}")
print(f"Password: {PASSWORD}")

# Client na HTTP_HOST=localhost
client = Client(HTTP_HOST="localhost")

# Step 1: GET login page
print("\n1. GET /customer/login/ (HTTP_HOST=localhost)")
response = client.get("/customer/login/")
print(f"   Status: {response.status_code}")
html = response.content.decode()
print(f"   Has <form>: {'<form' in html}")
print(f"   Has csrfmiddlewaretoken: {'csrfmiddlewaretoken' in html}")
print(f"   CSRF cookie: {'csrftoken' in response.cookies}")

# Step 2: POST login
print(f"\n2. POST /customer/login/ (phone={acc.phone})")
response = client.post("/customer/login/", {
    "phone": acc.phone,
    "password": PASSWORD,
}, HTTP_HOST="localhost")
print(f"   Status: {response.status_code}")
print(f"   Redirect: {response.get('Location', 'N/A')}")

# Check authentication
print(f"\n3. Session authenticated: {'_auth_user_id' in client.session}")

# Step 3: GET dashboard
print(f"\n4. GET /app/dashboard/")
response = client.get("/app/dashboard/", HTTP_HOST="localhost")
print(f"   Status: {response.status_code}")

if response.status_code == 200:
    print(f"   ✅ Login inafanya kazi - dashboard accessible")
    print(f"   Size: {len(response.content)} bytes")
elif response.status_code == 302:
    print(f"   ⚠️  Redirect kwenda: {response.get('Location')}")
elif response.status_code == 500:
    print(f"   ❌ 500 error kwenye dashboard")
    content = response.content.decode('utf-8', errors='ignore')
    # Tafuta error message
    import re
    error_match = re.search(r'<pre[^>]*>([^<]+)</pre>', content)
    if error_match:
        print(f"   Error: {error_match.group(1)[:300]}")

# Step 4: Try username
print(f"\n5. POST /customer/login/ (username={acc.username})")
client2 = Client(HTTP_HOST="localhost")
client2.get("/customer/login/")
response = client2.post("/customer/login/", {
    "phone": acc.username,
    "password": PASSWORD,
}, HTTP_HOST="localhost")
print(f"   Status: {response.status_code}")
print(f"   Redirect: {response.get('Location', 'N/A')}")