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

# Additional manual fixes (just in case)
manual_fixes = {
    "ÃƒÆ'Ã‚Â¢ÃƒÂ¢â€šÂ¬ÃƒÂ¢â€šÂ¬Ã‚Â"": "—",
    "ÃƒÆ'Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬": "–",
    "ÃƒÆ'Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â": " ",  # nbsp variant
    "ÃƒÆ'Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ'Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â": "—",
}

for bad, good in manual_fixes.items():
    if bad in fixed:
        n = fixed.count(bad)
        fixed = fixed.replace(bad, good)
        print(f"  Manual fix: {n}× '{bad[:30]}...' → '{good}'")

# Apply fix
if fixed != orig:
    p.write_text(fixed, encoding="utf-8")
    print(f"\n[OK] ftfy fixed mojibake ({len(orig) - len(fixed)} chars difference)")
else:
    print("\n[SKIP] No changes (ftfy found nothing)")
