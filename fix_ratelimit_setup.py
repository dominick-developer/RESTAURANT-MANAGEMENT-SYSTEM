"""Ongeza django_ratelimit + cache settings."""
from pathlib import Path

p = Path("config/settings.py")
c = p.read_text(encoding="utf-8")
orig = c

# INSTALLED_APPS
if '"django_ratelimit"' not in c:
    anchor = '    "core",'
    if anchor in c:
        c = c.replace(anchor, '    "django_ratelimit",\n' + anchor, 1)
        print("[OK] django_ratelimit -> INSTALLED_APPS")

# CACHES
if "CACHES = {" not in c:
    anchor = "DEFAULT_AUTO_FIELD"
    idx = c.find(anchor)
    if idx > 0:
        caches_block = (
            "# Rate limit cache (per-process; production-scale needs Redis)\n"
            "CACHES = {\n"
            '    "default": {\n'
            '        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",\n'
            '        "LOCATION": "ratelimit",\n'
            "    }\n"
            "}\n\n"
        )
        c = c[:idx] + caches_block + c[idx:]
        print("[OK] CACHES added")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] settings.py saved")
else:
    print("[SKIP] settings already configured")
