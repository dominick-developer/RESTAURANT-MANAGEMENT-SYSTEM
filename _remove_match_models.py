from pathlib import Path
import re

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# Ondoa block ya Match Day (MatchEvent, TableReservation, MatchDayMenu)
# Tafuta block kuanzia "# MATCH DAY MODE" hadi mwisho wa MatchDayMenu class

patterns = [
    # MatchEvent class
    re.compile(r'\n\nclass MatchEvent\(models\.Model\):.*?(?=\n\nclass |\Z)', re.DOTALL),
    # TableReservation class
    re.compile(r'\n\nclass TableReservation\(models\.Model\):.*?(?=\n\nclass |\Z)', re.DOTALL),
    # MatchDayMenu class
    re.compile(r'\n\nclass MatchDayMenu\(models\.Model\):.*?(?=\n\nclass |\Z)', re.DOTALL),
    # Comment header
    re.compile(r'\n\n# ═+\n# MATCH DAY MODE.*?═+\n', re.DOTALL),
]

count = 0
for pattern in patterns:
    new_c = pattern.sub("", c)
    if new_c != c:
        c = new_c
        count += 1
        print(f"[OK] Removed block ({count})")

# Safisha newlines nyingi
c = re.sub(r'\n{4,}', '\n\n\n', c)

p.write_text(c, encoding="utf-8")
print(f"\n[OK] models.py updated ({count} blocks removed)")
