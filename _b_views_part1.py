from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")
p = Path("core/views_customer_app.py")
b = p.with_suffix(f".bak_{ts}.py")
b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
print(f"[OK] Backup: {b.name}")

c = p.read_text(encoding="utf-8")
lines = c.split("\n")

# ─── 1. Add imports at top (after existing) ───
if "from datetime import timedelta" not in c:
    # Add after "from datetime import datetime" line 3
    for i, line in enumerate(lines):
        if line.startswith("from datetime import datetime"):
            lines.insert(i + 1, "from datetime import timedelta")
            break
    print("[OK] datetime.timedelta imported")

if "import math" not in c:
    # Add after datetime import block
    for i, line in enumerate(lines):
        if line.startswith("from datetime import timedelta"):
            lines.insert(i + 1, "import math")
            break
    print("[OK] math imported")

# Reconstruct
c = "\n".join(lines)

# ─── 2. Add helper haversine ───
if "def _haversine_km(" not in c:
    helper = '''

def _haversine_km(lat1, lon1, lat2, lon2):
    """Umbali kati ya pointi 2 (km)."""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2)
    return R * 2 * math.asin(math.sqrt(a))

'''
    # Insert after _get_preference function
    idx = c.find("def _get_preference")
    if idx > 0:
        # Find next \n\ndef
        next_def = c.find("\n\n# ", idx)
        if next_def > 0:
            c = c[:next_def] + helper + c[next_def:]
            print("[OK] _haversine_km helper imeongezwa")

p.write_text(c, encoding='utf-8')
print('[OK] imports + helper phase complete')
'@
