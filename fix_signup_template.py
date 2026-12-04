from pathlib import Path
import shutil
from datetime import datetime

path = Path("templates/core/signup/customer.html")
content = path.read_text(encoding="utf-8")

# Backup
backup = Path("backups") / ("customer_signup_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".html")
Path("backups").mkdir(exist_ok=True)
shutil.copy(path, backup)
print("[BACKUP] " + str(backup))

original = content

# Fix 1: line 53 - prefill.full_name
old1 = '{{ form_data.full_name|default:prefill.full_name }}'
new1 = '{{ form_data.full_name|default:request.GET.name|default:"" }}'

# Fix 2: line 75 - prefill.contact
old2 = '{{ form_data.contact|default:prefill.contact }}'
new2 = '{{ form_data.contact|default:request.GET.contact|default:"" }}'

if old1 in content:
    content = content.replace(old1, new1, 1)
    print("[OK] Line 53 fixed: prefill.full_name -> request.GET.name")
else:
    print("[SKIP] Line 53 pattern haipo")

if old2 in content:
    content = content.replace(old2, new2, 1)
    print("[OK] Line 75 fixed: prefill.contact -> request.GET.contact")
else:
    print("[SKIP] Line 75 pattern haipo")

if content != original:
    path.write_text(content, encoding="utf-8")
    print("[SAVED] Template imehifadhiwa")
else:
    print("[WARN] Hakuna mabadiliko")