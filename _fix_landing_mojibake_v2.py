from pathlib import Path
from datetime import datetime

p = Path("templates/landing/landing.html")
c = p.read_text(encoding="utf-8")
orig = c

# Backup
backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
backup.write_text(c, encoding="utf-8")
print(f"[OK] Backup: {backup.name}")

# ─── Fix mojibake (UTF-8 misinterpreted as Windows-1252) ───
FIXES = {
    "â€\"": "—",       # em dash
    "â€“": "–",        # en dash
    "â€˜": "'",       # left single quote
    "â€™": "'",       # right single quote
    "â€œ": '"',       # left double quote
    "â€\x9d": '"',    # right double quote
    "â€¦": "...",     # ellipsis
    "â€¢": "•",       # bullet
    "Ã©": "é",
    "Ã¨": "è",
    "Ã ": "à",
    "Ã¢": "â",
    "Ã®": "î",
    "Ã´": "ô",
    "Ã¹": "ù",
    "Ã±": "ñ",
    "Ã§": "ç",
    "Ã¼": "ü",
    "Ã¶": "ö",
    "Ã¤": "ä",
    "Ãœ": "Ü",
    "Ã„": "Ä",
    "Ã–": "Ö",
    "ÃŸ": "ß",
    "Â©": "©",
    "Â®": "®",
    "â„¢": "™",
    "Â°": "°",
    "â‚¬": "€",
    "Â£": "£",
    "Â±": "±",
    "â‰¤": "≤",
    "â‰¥": "≥",
    "â†'": "→",
    "â† ": "←",
    "â†‘": "↑",
    "â†“": "↓",
}

count = 0
for bad, good in FIXES.items():
    if bad in c:
        n = c.count(bad)
        c = c.replace(bad, good)
        count += n
        print(f"  Fixed {n}× '{bad}' → '{good}'")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print(f"\n[OK] {count} mojibake characters fixed")
else:
    print("\n[SKIP] No mojibake found")
