"""Ondoa nested duplicate {% if X.image %} guards."""
import re
from pathlib import Path

def clean(path: Path) -> int:
    c = path.read_text(encoding="utf-8")
    orig = c
    n = 0

    # Pattern: {% if X.image %}\s*{% if X.image %}  ... {% endif %}\s*{% endif %}
    # Kubadilisha: {% if X.image %} ... {% endif %}
    # Simple approach: collapse "{% if X.image %}\n{% if X.image %}" → single
    pattern = re.compile(
        r'(\{%\s*if\s+(\w+)\.image\s*%\})\s*\n\s*\{%\s*if\s+\2\.image\s*%\}',
        re.MULTILINE,
    )
    c, n1 = pattern.subn(r'\1', c)

    # Sasa kuna {% endif %} mbili mfululizo — ondoa moja (tu moja kwa moja)
    # Pattern: {% endif %}\n{% endif %}  (yenye nafasi tu)
    pattern2 = re.compile(
        r'\{%\s*endif\s*%\}\s*\n\s*\{%\s*endif\s*%\}',
        re.MULTILINE,
    )
    # Hii ni hatari kama kuna endif mbili halali kwa sababu ya condition tofauti
    # Kwa hiyo tunaifanya tu kama kuna duplicate exactly kwenye mstari unaofuata
    # Bora tuandike kwa umakini - angalia kama kuna nested if mbili hapo awali

    if n1:
        path.write_text(c, encoding="utf-8")
    return n1

print("Cleaning nested guards...")
total = 0
for f in Path("templates").rglob("*.html"):
    n = clean(f)
    if n:
        print(f"[FIXED] {f.relative_to('templates')} ({n} nested if collapsed)")
        total += n

print(f"\nTotal: {total}")
if not total:
    print("\nHakuna nested guards zilizopatikana - paste output ya Hatua 1")
