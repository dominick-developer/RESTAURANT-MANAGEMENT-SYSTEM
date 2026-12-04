from pathlib import Path
import shutil
from datetime import datetime

path = Path("core/urls.py")
content = path.read_text(encoding="utf-8")
lines = content.split("\n")

# Backup
backup = Path("backups") / ("urls_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".py")
Path("backups").mkdir(exist_ok=True)
shutil.copy(path, backup)

if "landing_views.restaurants_list" not in content:
    # Find last "]" line
    last_bracket_idx = None
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].strip() == "]":
            last_bracket_idx = i
            break
    
    if last_bracket_idx is not None:
        lines.insert(last_bracket_idx, '    path("restaurants/", landing_views.restaurants_list, name="restaurants_list"),')
        path.write_text("\n".join(lines), encoding="utf-8")
        print("[OK] restaurants_list URL imeongezwa")
    else:
        print("[ERROR] Sikuweza kupata closing bracket ]")
else:
    print("[SKIP] URL tayari ipo")

# Verify
final = path.read_text(encoding="utf-8")
if 'name="restaurants_list"' in final:
    print("[OK] URL ipo kwenye urls.py")
else:
    print("[ERROR] URL haipo")