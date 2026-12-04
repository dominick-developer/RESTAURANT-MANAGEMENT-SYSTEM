from pathlib import Path
import shutil
from datetime import datetime

path = Path("core/urls.py")
content = path.read_text(encoding="utf-8")
lines = content.split("\n")

# Backup
backup_dir = Path("backups")
backup_dir.mkdir(exist_ok=True)
backup = backup_dir / ("urls_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".py")
shutil.copy(path, backup)
print("[BACKUP] " + str(backup))

changed = False

# ═══ STEP 1: Add import ═══
if "from . import landing_views" not in content:
    # Find where legal_views is imported
    insert_at = None
    for i, line in enumerate(lines):
        if "from . import legal_views" in line:
            insert_at = i + 1
            break
        elif "from . import views" in line and "from . import" in line and "views_credibility" not in line and "views_customer" not in line:
            # Fallback: after first "from . import views"
            if insert_at is None:
                insert_at = i + 1
    
    if insert_at:
        lines.insert(insert_at, "from . import landing_views")
        print("[OK] landing_views import imeongezwa line " + str(insert_at + 1))
        changed = True
    else:
        print("[ERROR] Sikuweza kupata line ya import")
else:
    print("[SKIP] Import tayari ipo")

# ═══ STEP 2: Add URLs before last "]" ═══
if "landing_views.request_installation" not in "\n".join(lines):
    # Find the LAST line that is just "]"
    last_bracket_idx = None
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].strip() == "]":
            last_bracket_idx = i
            break
    
    if last_bracket_idx is not None:
        urls_block = [
            "    # === LANDING PAGE ===",
            '    path("welcome/", landing_views.landing_page, name="welcome"),',
            '    path("request-installation/", landing_views.request_installation, name="request_installation"),',
            '    path("request-installation/success/", landing_views.request_installation_success, name="request_installation_success"),',
            '    path("request-demo/", landing_views.request_demo, name="request_demo"),',
            '    path("request-demo/success/", landing_views.request_demo_success, name="request_demo_success"),',
            "",
            "    # === ADMIN REQUEST MANAGEMENT ===",
            '    path("platform/installation-requests/", landing_views.admin_installation_requests, name="admin_installation_requests"),',
            '    path("platform/installation-requests/<int:request_id>/", landing_views.admin_installation_request_detail, name="admin_installation_request_detail"),',
            '    path("platform/installation-requests/<int:request_id>/convert/", landing_views.admin_convert_to_restaurant, name="admin_convert_to_restaurant"),',
            '    path("platform/demo-requests/", landing_views.admin_demo_requests, name="admin_demo_requests"),',
        ]
        
        # Insert before the last ]
        for line in reversed(urls_block):
            lines.insert(last_bracket_idx, line)
        
        print("[OK] URLs zimeongezwa kabla ya ] line " + str(last_bracket_idx + 1))
        changed = True
    else:
        print("[ERROR] Sikuweza kupata closing bracket ]")
else:
    print("[SKIP] URLs tayari zipo")

# ═══ STEP 3: Save ═══
if changed:
    path.write_text("\n".join(lines), encoding="utf-8")
    print("[OK] urls.py imehifadhiwa")
else:
    print("[SKIP] Hakuna mabadiliko")

# ═══ STEP 4: Verify ═══
print("\n[VERIFY]")
final = path.read_text(encoding="utf-8")
checks = [
    ("Import", "from . import landing_views"),
    ("welcome URL", 'name="welcome"'),
    ("request_installation URL", 'name="request_installation"'),
    ("request_demo URL", 'name="request_demo"'),
    ("admin_installation_requests URL", 'name="admin_installation_requests"'),
    ("admin_demo_requests URL", 'name="admin_demo_requests"'),
]
for label, marker in checks:
    status = "OK" if marker in final else "MISSING"
    print("   [" + status + "] " + label)