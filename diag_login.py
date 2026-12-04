from pathlib import Path
import re

print("=" * 70)
print("CUSTOMER LOGIN DIAGNOSTIC")
print("=" * 70)

# 1. Angalia customer_login view
print("\n1. CUSTOMER_LOGIN VIEW (kutoka views_customer_auth.py):")
path = Path("core/views_customer_auth.py")
if path.exists():
    content = path.read_text(encoding="utf-8")
    # Find customer_login function
    match = re.search(r'(@\w+(?:\([^)]*\))?\n)*def customer_login\([^)]*\):(.*?)(?=\n(?:@|def |\Z))', content, re.DOTALL)
    if match:
        print(match.group(0))
    else:
        idx = content.find("def customer_login")
        if idx >= 0:
            end = content.find("\ndef ", idx + 10)
            if end == -1:
                end = len(content)
            print(content[idx:end])
else:
    print("❌ File haipo")

# 2. Angalia login template
print("\n2. CUSTOMER LOGIN TEMPLATE:")
templates = [
    "templates/core/customer/login.html",
    "templates/core/customer_app/login.html",
    "templates/core/customer_auth/login.html",
]
for t in templates:
    if Path(t).exists():
        print(f"✅ {t}")
        # Onyesha form fields
        content = Path(t).read_text(encoding="utf-8")
        forms = re.findall(r'<input[^>]*name=["\']([^"\']+)["\'][^>]*>', content)
        print(f"   Form fields: {forms}")
        
        # Onyesha error display
        if "error" in content.lower() or "message" in content.lower():
            print(f"   Ina error display")
    else:
        print(f"❌ {t} haipo")

# 3. CustomerAccount model
print("\n3. CUSTOMERACCOUNT MODEL:")
try:
    from core.models import CustomerAccount
    print(f"   ✅ Model ipo")
    print(f"   Fields:")
    for field in CustomerAccount._meta.get_fields():
        if field.name != "id":
            print(f"     - {field.name}: {field.__class__.__name__}")
    
    count = CustomerAccount.objects.count()
    print(f"   Records: {count}")
    
    if count > 0:
        # Onyesha sample
        sample = CustomerAccount.objects.first()
        print(f"   Sample account:")
        for field in CustomerAccount._meta.get_fields():
            if field.name in ["email", "phone", "full_name", "is_active", "is_verified"]:
                try:
                    val = getattr(sample, field.name, None)
                    print(f"     {field.name}: {val}")
                except:
                    pass
except Exception as e:
    print(f"   ❌ {e}")

# 4. Kagua authentication backend
print("\n4. AUTH BACKENDS:")
from django.conf import settings
print(f"   AUTH_USER_MODEL: {settings.AUTH_USER_MODEL}")
print(f"   Backends: {settings.AUTHENTICATION_BACKENDS}")

# 5. Django check
print("\n5. DJANGO CHECK:")
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.core.management import call_command
from io import StringIO
out = StringIO()
try:
    call_command("check", stdout=out, stderr=out)
    result = out.getvalue()
    if "issues" in result.lower() or "error" in result.lower():
        print(result)
    else:
        print("   ✅ Hakuna errors")
except SystemExit:
    print("   ⚠️  Check imeshindwa")