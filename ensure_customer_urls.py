from pathlib import Path
import re

# Tafuta file yoyote ina "app_name" ya customer_app au urlpatterns + "dashboard" name
candidates = []
for f in Path(".").rglob("urls.py"):
    if any(x in str(f) for x in ("venv", ".venv", "__pycache__", "site-packages")):
        continue
    c = f.read_text(encoding="utf-8", errors="ignore")
    if "customer_app" in c and "urlpatterns" in c:
        candidates.append((str(f), c))
    elif re.search(r'app_name\s*=\s*["\']customer_app["\']', c):
        candidates.append((str(f), c))

if not candidates:
    print("[ERROR] Sikuipata file yoyote ya customer_app URLs.")
    print("         Tafuta kwa mkono: Get-ChildItem -Recurse -Filter urls.py")
    raise SystemExit(1)

# Chagua file yenye app_name = customer_app (kama ipo)
target = None
for path, c in candidates:
    if re.search(r'app_name\s*=\s*["\']customer_app["\']', c):
        target = (path, c)
        break
if not target:
    target = candidates[0]

url_file, c = target
print(f"[OK] File ya URLs: {url_file}")

# Ongeza URLs zinazokosekana
to_add = []
if 'name="my_orders"' not in c and "name='my_orders'" not in c:
    to_add.append('    path("orders/", views_customer_app.my_orders, name="my_orders"),')
if 'name="scan_qr"' not in c and "name='scan_qr'" not in c:
    to_add.append('    path("scan-qr/", views_customer_app.scan_qr, name="scan_qr"),')
if 'name="scan_qr_process"' not in c:
    to_add.append('    path("scan-qr/process/", views_customer_app.scan_qr_process, name="scan_qr_process"),')

if not to_add:
    print("[OK] URLs zote zipo tayari.")
    raise SystemExit(0)

# Ongeza kabla ya ']' ya mwisho ya urlpatterns
pattern = re.compile(r"(urlpatterns\s*=\s*\[)([\s\S]*?)(\n\])")
def repl(m):
    return m.group(1) + m.group(2) + "\n" + "\n".join(to_add) + m.group(3)
new_c = pattern.sub(repl, c, count=1)

if new_c == c:
    print("[WARN] Regex haikufanikiwa. Ongeza hizi kwa mkono kwenye urlpatterns list:")
    for line in to_add:
        print(f"     {line.strip()}")
else:
    Path(url_file).write_text(new_c, encoding="utf-8")
    print(f"[OK] URLs zimeongezwa kwenye {url_file}:")
    for line in to_add:
        print(f"     {line.strip()}")
