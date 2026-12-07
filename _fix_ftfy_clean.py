from pathlib import Path
from datetime import datetime

try:
    import ftfy
except ImportError:
    print("[ERR] ftfy haijasakinishwa. Run: pip install ftfy")
    raise SystemExit(1)

p = Path("templates/landing/landing.html")
c = p.read_text(encoding="utf-8")
orig = c

# Backup
backup = p.with_suffix(f".bak_ftfy_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
backup.write_text(c, encoding="utf-8")
print(f"[OK] Backup: {backup.name}")

# Use ftfy to fix ALL mojibake
fixed = ftfy.fix_text(c)

if fixed != orig:
    p.write_text(fixed, encoding="utf-8")
    diff = len(orig) - len(fixed)
    print(f"[OK] ftfy fixed mojibake ({diff} chars difference)")
else:
    print("[SKIP] No changes (ftfy found nothing)")
