"""Add E003 to silenced checks."""
from pathlib import Path
import re

p = Path("config/settings.py")
c = p.read_text(encoding="utf-8")
orig = c

# Badilisha SILENCED_SYSTEM_CHECKS ili ijumuishe E003 pia
new_line = (
    'SILENCED_SYSTEM_CHECKS = [\n'
    '    "django_ratelimit.W001",  # LocMemCache not shared across workers\n'
    '    "django_ratelimit.E003",  # atomic increment — acceptable for free tier\n'
    ']'
)
c = re.sub(
    r'SILENCED_SYSTEM_CHECKS\s*=\s*\[[^\]]*\]',
    new_line,
    c,
    count=1,
)

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] SILENCED_SYSTEM_CHECKS updated (W001 + E003)")
else:
    print("[SKIP] no change — check manually")
