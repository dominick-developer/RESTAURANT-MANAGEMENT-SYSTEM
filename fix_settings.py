from pathlib import Path
import re
import shutil
from datetime import datetime

path = Path("config/settings.py")
content = path.read_text(encoding="utf-8")

# Backup
backup = Path("backups") / ("settings_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".py")
Path("backups").mkdir(exist_ok=True)
shutil.copy(path, backup)
print(f"[BACKUP] {backup}")

# Fix 1: Remove double commas
old_double = "XFrameOptionsMiddleware\",,"
new_single = "XFrameOptionsMiddleware\","

if old_double in content:
    content = content.replace(old_double, new_single)
    print("[OK] Double comma imeondolewa kwenye line 33")

# Fix 2: Check kama middleware tayari ipo (kuzuia duplicates)
if "DashboardRedirectMiddleware" in content:
    print("[INFO] DashboardRedirectMiddleware tayari ipo")
    
    # Verify hakuna duplicates
    count = content.count("DashboardRedirectMiddleware")
    if count > 1:
        print(f"[WARN] Middleware ipo mara {count} - tunaondoa duplicates")
        # Keep only first occurrence
        lines = content.split("\n")
        seen = False
        new_lines = []
        for line in lines:
            if "DashboardRedirectMiddleware" in line:
                if not seen:
                    new_lines.append(line)
                    seen = True
                else:
                    print(f"[DELETED] duplicate: {line.strip()}")
            else:
                new_lines.append(line)
        content = "\n".join(new_lines)
else:
    # Add middleware at end of MIDDLEWARE list
    print("[INFO] Tunaongeza DashboardRedirectMiddleware")
    
    # Find MIDDLEWARE list
    middleware_match = re.search(r'MIDDLEWARE\s*=\s*\[(.*?)\]', content, re.DOTALL)
    if middleware_match:
        old_block = middleware_match.group(0)
        
        # Determine the last non-empty line
        lines = old_block.split("\n")
        # Remove trailing empty lines and closing ]
        while lines and (not lines[-1].strip() or lines[-1].strip() == "]"):
            lines.pop()
        
        # Add new middleware line
        lines.append('    "core.middleware_dashboard.DashboardRedirectMiddleware",')
        lines.append("]")
        
        new_block = "\n".join(lines)
        content = content.replace(old_block, new_block, 1)
        print("[OK] Middleware imeongezwa")

# Save
path.write_text(content, encoding="utf-8")
print("[SAVED] settings.py imehifadhiwa")

# Verify syntax
import ast
try:
    ast.parse(content)
    print("[OK] Syntax ni SAHIHI ✅")
except SyntaxError as e:
    print(f"[ERROR] Syntax: {e}")
    print(f"  Line {e.lineno}: {e.text}")