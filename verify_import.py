# Verify by attempting to import the module
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

try:
    from core import views
    if hasattr(views, "log_action"):
        print("✅ SUCCESS: log_action ipo kwenye views module")
    else:
        print("❌ FAIL: log_action haipo kwenye views module")
except Exception as e:
    print(f"❌ FAIL: {e}")

# Check the actual file
with open("core/views.py", encoding="utf-8") as f:
    lines = f.readlines()[:30]

print("\nFirst 30 lines ya views.py:")
print("=" * 70)
for i, line in enumerate(lines, 1):
    marker = " ← HERE" if "log_action" in line else ""
    print(f"{i:3}: {line.rstrip()}{marker}")
print("=" * 70)