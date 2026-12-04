from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")
p = Path("core/views_customer_app.py")
b = p.with_suffix(f".bak_{ts}.py")
b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
print(f"[OK] Backup: {b.name}")

lines = p.read_text(encoding="utf-8").split("\n")

# ─── 1. Add `from datetime import timedelta` and `import math` if missing ───
c = "\n".join(lines)
need_td = "from datetime import timedelta" not in c
need_math = "import math" not in c or c.find("import math") < 0

# Find last top-level import line (line starting with "from " or "import " in first 30 lines)
last_import_idx = -1
for i, line in enumerate(lines[:30]):
    s = line.strip()
    if s.startswith("from ") or s.startswith("import "):
        last_import_idx = i

inserts = []
if need_td:
    inserts.append("from datetime import timedelta")
if need_math:
    inserts.append("import math")

if inserts and last_import_idx >= 0:
    # Insert AFTER last import line, in reverse so order doesn't shift
    for k, imp in enumerate(reversed(inserts)):
        lines.insert(last_import_idx + 1, imp)
    print(f"[OK] Imports zimeongezwa: {inserts}")
elif inserts:
    # No imports found — insert after docstring
    print("[WARN] Hakuna imports zilizopatikana — ongeza manually")

# ─── 2. Add _haversine_km if missing ───
c = "\n".join(lines)
if "def _haversine_km(" not in c:
    helper = '''

def _haversine_km(lat1, lon1, lat2, lon2):
    """Umbali kati ya pointi 2 (km)."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return R * 2 * math.asin(math.sqrt(a))
'''
    # Insert after _get_preference function (before first major section)
    anchor_idx = -1
    for i, line in enumerate(lines):
        if "def _get_preference" in line:
            # Find end of that function (next blank line after a return)
            for j in range(i + 1, min(i + 15, len(lines))):
                if lines[j].strip().startswith("return"):
                    anchor_idx = j + 1
                    break
            break
    if anchor_idx > 0:
        lines = lines[:anchor_idx] + helper.split("\n") + lines[anchor_idx:]
        print("[OK] _haversine_km imeongezwa")
    else:
        # Fallback: add right after the last import
        lines = lines[:last_import_idx + 2] + helper.split("\n") + lines[last_import_idx + 2:]
        print("[OK] _haversine_km imeongezwa (fallback)")
else:
    print("[SKIP] _haversine_km tayari ipo")

p.write_text("\n".join(lines), encoding="utf-8")
print("[OK] views_customer_app.py imehifadhiwa")

# ─── 3. Verify ───
c = p.read_text(encoding="utf-8")
print("\n═══ Verify ═══")
for needle in ["from datetime import timedelta", "import math", "def _haversine_km"]:
    ok = needle in c
    print(f"  {'✅' if ok else '❌'} {needle}")
