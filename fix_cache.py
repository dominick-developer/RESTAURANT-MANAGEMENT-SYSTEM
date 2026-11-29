"""Badilisha LocMemCache -> DatabaseCache (shared across workers)."""
from pathlib import Path
import re

p = Path("config/settings.py")
c = p.read_text(encoding="utf-8")
orig = c

# Ondoa CACHES block yoyote iliyopo
c = re.sub(
    r'# Rate limit cache.*?\nCACHES = \{.*?\n\}\n',
    "",
    c,
    flags=re.DOTALL,
)

# Ongeza CACHES mpya kabla ya DEFAULT_AUTO_FIELD
anchor = "DEFAULT_AUTO_FIELD"
idx = c.find(anchor)
if idx > 0:
    new_block = (
        "# Rate limit cache (shared across gunicorn workers)\n"
        "CACHES = {\n"
        '    "default": {\n'
        '        "BACKEND": "django.core.cache.backends.db.DatabaseCache",\n'
        '        "LOCATION": "django_cache",\n'
        "    }\n"
        "}\n\n"
    )
    c = c[:idx] + new_block + c[idx:]

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] settings.py: DatabaseCache configured")
else:
    print("[SKIP] no changes")
