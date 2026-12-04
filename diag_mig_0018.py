from pathlib import Path

print("=" * 70)
print("DIAGNOSTIC: CustomerAccount migration")
print("=" * 70)

# 1. Migration 0018
mig = Path("core/migrations/0018_alter_customeraccount_id.py")
if mig.exists():
    print("\n✅ Migration 0018 ipo:")
    print("-" * 70)
    print(mig.read_text(encoding="utf-8"))
    print("-" * 70)
else:
    print("\n❌ Migration 0018 HAIPO")

# 2. CustomerAccount model
print("\n2. MODEL: CustomerAccount (kutoka models.py)")
models = Path("core/models.py").read_text(encoding="utf-8")
idx = models.find("class CustomerAccount")
if idx >= 0:
    end = models.find("\nclass ", idx + 10)
    if end == -1:
        end = len(models)
    block = models[idx:end]
    print("-" * 70)
    print(block[:800])
    print("-" * 70)
else:
    print("❌ CustomerAccount class haipo")

# 3. Migrations zote za core
print("\n3. MIGRATIONS ZOTE ZA CORE:")
for m in sorted(Path("core/migrations").glob("*.py")):
    if m.name != "__init__.py":
        print("   " + m.name)

# 4. Kama 0018 tayari ime-apply local?
print("\n4. LOCAL DATABASE STATE:")
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.db import connection
with connection.cursor() as cur:
    cur.execute("SELECT name FROM django_migrations WHERE app='core' AND name LIKE '0018%'")
    rows = cur.fetchall()
    if rows:
        print("   ⚠️  0018 IMESHA-APPLY kwenye local DB")
    else:
        print("   ✅ 0018 HAIJA-APPLY kwenye local DB")