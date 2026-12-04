from pathlib import Path

print("=" * 70)
print("DIAGNOSTIC: CustomerAccount + Migrations")
print("=" * 70)

# 1. CustomerAccount iko wapi?
print("\n1. CUSTOMERACCOUNT IKO WAPI?")
found = False
for py_file in Path("core").rglob("*.py"):
    if "__pycache__" in str(py_file) or "backups" in str(py_file):
        continue
    try:
        content = py_file.read_text(encoding="utf-8")
        if "class CustomerAccount" in content or "CustomerAccount(" in content:
            print(f"   ✅ {py_file}")
            found = True
    except Exception:
        pass

if not found:
    print("   ❌ CustomerAccount haipatikani kwenye file yoyote")

# 2. Migration 0019
print("\n2. MIGRATION 0019 INAFANYA NINI?")
mig19 = Path("core/migrations/0019_user_terms_accepted_at_user_terms_version.py")
if mig19.exists():
    print("-" * 70)
    print(mig19.read_text(encoding="utf-8")[:600])
    print("-" * 70)
else:
    print("   ❌ 0019 haipo")

# 3. Migrations zote za mwisho
print("\n3. MIGRATIONS ZOTE ZA MWISHO:")
for m in sorted(Path("core/migrations").glob("*.py"), reverse=True)[:8]:
    if m.name != "__init__.py":
        print(f"   {m.name}")

# 4. Local DB state
print("\n4. LOCAL DB MIGRATIONS (za mwisho):")
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.db import connection
with connection.cursor() as cur:
    cur.execute("SELECT name FROM django_migrations WHERE app='core' ORDER BY id DESC LIMIT 10")
    for row in cur.fetchall():
        print(f"   {row[0]}")