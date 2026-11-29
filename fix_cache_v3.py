"""Badilisha DatabaseCache -> LocMemCache (free tier friendly)."""
import re
from pathlib import Path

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

# Ongeza LocMemCache + silence W001
block = (
    "# Rate limit cache (per-worker; free tier friendly)\n"
    "CACHES = {\n"
    '    "default": {\n'
    '        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",\n'
    '        "LOCATION": "ratelimit",\n'
    "    }\n"
    "}\n\n"
    "# django-ratelimit W001: LocMemCache is not shared across workers.\n"
    "# Acceptable for free tier (2 workers). Switch to Redis for production scale.\n"
    "SILENCED_SYSTEM_CHECKS = [\"django_ratelimit.W001\"]\n\n"
)

# Weka kabla ya DEFAULT_AUTO_FIELD
anchor = "DEFAULT_AUTO_FIELD"
idx = c.find(anchor)
if idx > 0:
    c = c[:idx] + block + c[idx:]
else:
    c = c.rstrip() + "\n\n" + block

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] settings.py: LocMemCache + SILENCED_SYSTEM_CHECKS")
else:
    print("[SKIP] no changes")
