import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.conf import settings

print("=" * 60)
print("MEDIA VERIFICATION")
print("=" * 60)
print(f"MEDIA_URL  = {settings.MEDIA_URL}")
print(f"MEDIA_ROOT = {settings.MEDIA_ROOT}")
print(f"Folder exists: {os.path.exists(settings.MEDIA_ROOT)}")
print(f"Menu folder:   {os.path.exists(os.path.join(settings.MEDIA_ROOT, 'menu'))}")

# Kagua urls.py ina static()
with open("config/urls.py", encoding="utf-8") as f:
    urls_content = f.read()
    if "MEDIA_URL" in urls_content and "static(" in urls_content:
        print("\n✅ urls.py ina media serving (DEBUG=True)")
    else:
        print("\n❌ urls.py HAIKUNA media serving – ongeza kwenye config/urls.py")