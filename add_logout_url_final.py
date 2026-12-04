from pathlib import Path
import shutil
from datetime import datetime

path = Path("core/customer_app_urls.py")
content = path.read_text(encoding="utf-8")

# Backup
backup = Path("backups") / ("customer_app_urls_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".py")
Path("backups").mkdir(exist_ok=True)
shutil.copy(path, backup)
print(f"[BACKUP] {backup}")

# Check kama tayari ipo
if "customer_logout" in content:
    print("[SKIP] customer_logout tayari ipo")
    exit(0)

lines = content.split("\n")

# 1. Ongeza import ya views_customer_auth baada ya line 2
# Tafuta line yenye "from . import views_customer_app as app"
import_idx = None
for i, line in enumerate(lines):
    if "from . import views_customer_app" in line:
        import_idx = i
        break

if import_idx is not None:
    # Check kama views_customer_auth tayari ime-import
    has_auth_import = any("views_customer_auth" in l for l in lines[:20])
    
    if not has_auth_import:
        lines.insert(import_idx + 1, "from . import views_customer_auth as customer_auth")
        print(f"[OK] Import ya customer_auth imeongezwa kwenye line {import_idx + 2}")

# 2. Ongeza logout URL baada ya settings
settings_idx = None
for i, line in enumerate(lines):
    if 'name="settings"' in line and 'path("settings/"' in line:
        settings_idx = i
        break

if settings_idx is not None:
    logout_line = '    path("logout/", customer_auth.customer_logout, name="customer_logout"),'
    lines.insert(settings_idx + 1, logout_line)
    print(f"[OK] Logout URL imeongezwa kwenye line {settings_idx + 2}")
else:
    print("[ERROR] Settings line haipatikani")
    exit(1)

# Save
content = "\n".join(lines)
path.write_text(content, encoding="utf-8")
print("[OK] File imehifadhiwa")

# Verify
print("\n=== VERIFY ===")
final = path.read_text(encoding="utf-8")
if "customer_logout" in final:
    print("✅ customer_logout ipo kwenye file")
else:
    print("❌ customer_logout haipo")

if "from . import views_customer_auth" in final:
    print("✅ views_customer_auth import ipo")
else:
    print("❌ views_customer_auth import haipo")

# Show first 5 lines na logout line
print("\n=== MISTARI 5 YA MWANZO ===")
for i, line in enumerate(final.split("\n")[:5], 1):
    print(f"{i:3}: {line}")

print("\n=== LOGOUT LINE ===")
for i, line in enumerate(final.split("\n"), 1):
    if "customer_logout" in line:
        print(f"{i:3}: {line}")