from pathlib import Path
import re
from datetime import datetime

p = Path("templates/landing/landing.html")
c = p.read_text(encoding="utf-8")
orig = c

# Backup
backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
backup.write_text(c, encoding="utf-8")
print(f"[OK] Backup: {backup.name}")

# ─── 1. Fix mojibake ya herufi moja ───
single_fixes = {
    "ГѓЖ’Г†вЂ™ГѓвЂ Гўв‚¬в„ў": "—",
    "вЂ“": "–",
    "вЂ”": "—",
    "вЂ™": "'",
    "вЂњ": '"',
    "вЂќ": '"',
    "вЂ¦": "...",
    "вЂў": "•",
    "Г©": "é",
    "ГЁ": "è",
    "Г ": "à",
    "Гў": "â",
    "Г®": "î",
    "Гґ": "ô",
    "Г№": "ù",
    "Г±": "ñ",
    "Г§": "ç",
    "Гј": "ü",
    "Г¶": "ö",
    "Г¤": "ä",
    "Гњ": "Ü",
    "Г„": "Ä",
    "Г–": "Ö",
    "Гџ": "ß",
    "В©": "©",
    "В®": "®",
    "в„ў": "™",
    "В°": "°",
    "в‚¬": "€",
    "ВЈ": "£",
    "В±": "±",
    "в‰¤": "≤",
    "в‰Ґ": "≥",
    "в†’": "→",
    "в† ": "←",
    "в†‘": "↑",
    "в†“": "↓",
}

for bad, good in single_fixes.items():
    if bad in c:
        c = c.replace(bad, good)

# ─── 2. Fix patterns za comments zenye mojibake (mistari ya <!-- ... -->) ───
# Ondoa comments zote zenye mojibake
def clean_comment(m):
    content = m.group(1)
    # Kama comment ina mojibake, ibadilishe kuwa comment safi
    if any(ch in content for ch in ["Г", "в", "Ж", "Ђ", "™", "¬"]):
        # Chukua maneno halisi (kama yapo)
        return "<!-- Section -->"
    return m.group(0)

c = re.sub(r'<!--([^>]*?)-->', clean_comment, c)

# ─── 3. Fix mojibake kubwa zaidi (blocks nzima) ───
# Badilisha "ГѓЖ’Г†вЂ™..." blocks zote kuwa empty
big_mojibake_pattern = re.compile(r'[ГѓЖ’Г†вЂ™™¬®©]{4,}[^\s<>]*[ГѓЖ’Г†вЂ™™¬®©]{4,}')
c = big_mojibake_pattern.sub("", c)

# ─── 4. Fix maandishi ya kawaida ───
# "TanzaTech Solutions Гѓ...Г... Restaurant & CafГѓ...Г... Manager" → "TanzaTech Solutions — Restaurant & Café Manager"
c = re.sub(r'TanzaTech Solutions\s+[^\s]*\s+Restaurant', 'TanzaTech Solutions — Restaurant', c)
c = re.sub(r'Restaurant & Caf[^\s]*\s+Manager', 'Restaurant & Café Manager', c)

# ─── 5. Safisha whitespace nyingi ───
c = re.sub(r'\n{3,}', '\n\n', c)
c = re.sub(r'[ \t]+$', '', c, flags=re.MULTILINE)

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] Mojibake cleaned from landing.html")
else:
    print("[SKIP] No mojibake found")
