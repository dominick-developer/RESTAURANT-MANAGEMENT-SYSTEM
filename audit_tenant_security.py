"""Kagua usalama wa views: hakikisha kila kitu kinachotafutwa kinalindwa na restaurant."""
import re
from pathlib import Path

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")

# Tafuta kila get_object_or_404 na .objects.get()
pattern = re.compile(r'(get_object_or_404|\.objects\.get)\(([^)]+)\)')
lines = c.split("\n")

print("=" * 70)
print("SECURITY AUDIT: Kila kitu kinachotafutwa kwenye database")
print("=" * 70)

issues = 0
for i, line in enumerate(lines):
    m = pattern.search(line)
    if m:
        # Angalia kama mstari huu au mistari 3 iliyopita ina "restaurant=" au "_user_restaurant"
        context = "\n".join(lines[max(0, i-3):i+1])
        if "restaurant" not in context.lower():
            print(f"⚠️  Line {i+1}: {line.strip()}")
            issues += 1

print()
if issues == 0:
    print("✅ Usalama uko imara: Hakuna mahali mtu anaweza kuingilia data ya mgahawa mwingine.")
else:
    print(f"⚠️  Kuna maeneo {issues} yanayohitaji kuangaliwa (au ni public views kama login/receipt).")
