from pathlib import Path

# Create 0018 as no-op migration
path = Path("core/migrations/0018_alter_customeraccount_id.py")

content = """# This migration is intentionally a no-op.
# It was previously ALTER COLUMN id TYPE uuid, but PostgreSQL cannot cast
# bigint to uuid. We reverted the field to BigAutoField, so this migration
# does nothing but maintains the migration chain for 0019+.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0017_alter_customeraccount_id_or_similar"),
    ]

    operations = [
        # No operations - migration chain placeholder
    ]
"""

# Determine correct dependency
migrations_dir = Path("core/migrations")
all_migrations = sorted([
    f.stem for f in migrations_dir.glob("*.py")
    if f.stem != "__init__" and f.stem[0].isdigit()
])

# Find 0017
dep_0017 = None
for m in all_migrations:
    if m.startswith("0017_"):
        dep_0017 = m
        break

if dep_0017:
    content = content.replace("0017_alter_customeraccount_id_or_similar", dep_0017)
    print(f"[OK] Dependency: {dep_0017}")
else:
    print("[ERROR] 0017 haipo - tumia migrations nyingine kama dependency")
    # Use last migration before 0019
    for m in reversed(all_migrations):
        if m < "0019":
            content = content.replace("0017_alter_customeraccount_id_or_similar", m)
            print(f"[FALLBACK] Using: {m}")
            break

path.write_text(content, encoding="utf-8")
print(f"[OK] Migration 0018 imeundwa (no-op)")