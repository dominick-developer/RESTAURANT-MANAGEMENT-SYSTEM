from pathlib import Path
from datetime import datetime

p = Path("config/urls.py")
if not p.exists():
    print("[ERROR] config/urls.py haipo")
    raise SystemExit(1)

# Backup
backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py")
backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
print(f"[OK] Backup: {backup.name}")

lines = p.read_text(encoding="utf-8").split("\n")

# Onyesha mistari 10-16 kwanza
print("\n=== KABLA ===")
for i in range(9, min(16, len(lines))):
    print(f"{i+1:3}: {lines[i]}")

# Ondoa mistari yenye views_customer_app (duplikate zilizowekwa vibaya)
removed = []
new_lines = []
for i, line in enumerate(lines):
    s = line.strip()
    if (
        "views_customer_app.my_orders" in s or
        "views_customer_app.scan_qr" in s or
        "views_customer_app.scan_qr_process" in s
    ):
        removed.append((i + 1, line))
    else:
        new_lines.append(line)

if not removed:
    print("\n[INFO] Hakuna mistari ya views_customer_app iliyopatikana — tayari ni safi?")
else:
    print(f"\n[OK] Mistari {len(removed)} imeondolewa:")
    for n, l in removed:
        print(f"     Line {n}: {l.strip()}")
    p.write_text("\n".join(new_lines), encoding="utf-8")

# Onyesha matokeo
print("\n=== BAADA ===")
final = p.read_text(encoding="utf-8").split("\n")
for i in range(9, min(16, len(final))):
    print(f"{i+1:3}: {final[i]}")
