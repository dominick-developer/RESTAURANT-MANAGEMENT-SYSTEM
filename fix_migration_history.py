"""
Insert 0018 into django_migrations via raw SQL.
Bypasses Django consistency check - safe because 0018 is no-op.
"""
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.db import connection
from django.utils import timezone

MIGRATION_NAME = "0018_alter_customeraccount_id"
APP = "core"

print("=" * 70)
print("FIX: Insert 0018 into django_migrations")
print("=" * 70)

with connection.cursor() as cur:
    # 1. Check kama 0018 tayari ipo
    cur.execute(
        "SELECT COUNT(*) FROM django_migrations WHERE app=%s AND name=%s",
        [APP, MIGRATION_NAME]
    )
    exists = cur.fetchone()[0]
    
    if exists:
        print(f"[SKIP] {APP}.{MIGRATION_NAME} tayari ipo kwenye django_migrations")
    else:
        # 2. Insert 0018
        cur.execute(
            "INSERT INTO django_migrations (app, name, applied) VALUES (%s, %s, %s)",
            [APP, MIGRATION_NAME, timezone.now()]
        )
        print(f"[OK] {APP}.{MIGRATION_NAME} imeingizwa kwenye django_migrations")
    
    # 3. Verify
    print("\n=== django_migrations (5 za mwisho) ===")
    cur.execute("SELECT id, app, name, applied FROM django_migrations WHERE app=%s ORDER BY id DESC LIMIT 5", [APP])
    for row in cur.fetchall():
        print(f"  ID={row[0]}  {row[1]}.{row[2]}  ({row[3]})")

print("\n✅ Done. Sasa unaweza kuendesha: python manage.py migrate")