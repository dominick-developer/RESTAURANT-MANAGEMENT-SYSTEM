import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.db import connection

with connection.cursor() as cur:
    cur.execute("SELECT COUNT(*) FROM django_migrations WHERE app='core' AND name LIKE '0018%'")
    count = cur.fetchone()[0]
    if count > 0:
        cur.execute("DELETE FROM django_migrations WHERE app='core' AND name LIKE '0018%'")
        print(f"[OK] {count} record ya 0018 imefutwa kwenye django_migrations")
    else:
        print("[SKIP] 0018 haikuwa kwenye django_migrations")