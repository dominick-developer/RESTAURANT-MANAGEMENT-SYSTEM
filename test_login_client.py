import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.test import Client
from core.models import CustomerAccount

print("=" * 70)
print("TEST LOGIN KAMA BROWSER")
print("=" * 70)

# Get account
acc = CustomerAccount.objects.first()
if not acc:
    print("❌ Hakuna account")
    exit(1)

print(f"Account: {acc.phone} / {acc.username}")

# Set known password
PASSWORD = "TestPass123!"
acc.set_password(PASSWORD)
acc.save()
print(f"Password: {PASSWORD}")

# Create client
client = Client()

# Step 1: GET login page (kupata CSRF cookie)
print("\n1. GET /customer/login/")
response = client.get("/customer/login/")
print(f"   Status: {response.status_code}")
print(f"   CSRF cookie set: {'csrftoken' in [k for k in response.cookies.keys()]}")
print(f"   Contains form: {'<form' in response.content.decode()}")
print(f"   Contains csrf_token: {'csrfmiddlewaretoken' in response.content.decode()}")

# Step 2: POST login
print(f"\n2. POST /customer/login/ (phone={acc.phone})")
response = client.post("/customer/login/", {
    "phone": acc.phone,
    "password": PASSWORD,
})
print(f"   Status: {response.status_code}")
print(f"   Redirect URL: {response.get('Location', 'N/A')}")

# Check kama logged in
print(f"\n3. Check authentication:")
print(f"   Session authenticated: {'_auth_user_id' in client.session}")

# Step 3: Try GET dashboard
print(f"\n4. GET /app/dashboard/")
response = client.get("/app/dashboard/")
print(f"   Status: {response.status_code}")

if response.status_code == 200:
    print(f"   ✅ LOGIN INAFANYA KAZI - dashboard accessible")
elif response.status_code == 302:
    print(f"   ⚠️  Redirect kwenda: {response.get('Location')}")
    print(f"   (Login imefanya kazi lakini dashboard inahitaji redirect nyingine)")
elif response.status_code == 500:
    print(f"   ❌ 500 error kwenye dashboard")
    print(f"   Preview: {response.content[:500].decode('utf-8', errors='ignore')}")

# Step 4: Test POST kwa username badala ya phone
print(f"\n5. POST /customer/login/ (username={acc.username})")
client2 = Client()
response = client2.get("/customer/login/")  # get CSRF
response = client2.post("/customer/login/", {
    "phone": acc.username,  # tumia username kwenye phone field
    "password": PASSWORD,
})
print(f"   Status: {response.status_code}")
print(f"   Redirect: {response.get('Location', 'N/A')}")