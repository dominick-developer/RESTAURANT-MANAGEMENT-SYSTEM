from pathlib import Path
import shutil
from datetime import datetime

# Files za kubadilisha
files_to_fix = [
    "core/views.py",
    "core/views_customer.py",
]

backup_dir = Path("backups") / ("views_redirect_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
backup_dir.mkdir(parents=True, exist_ok=True)

# Replacement block - smart redirect
REPLACEMENT = '''# Smart redirect badala ya error
        from core.models import CustomerAccount
        from django.shortcuts import redirect
        if isinstance(request.user, CustomerAccount):
            return redirect("/app/dashboard/")
        # Staff bila restaurant - redirect kwa login
        return redirect("/login/")'''

total_fixes = 0

for file_path in files_to_fix:
    path = Path(file_path)
    if not path.exists():
        print(f"[SKIP] {file_path} haipo")
        continue
    
    content = path.read_text(encoding="utf-8")
    original = content
    
    # Backup
    shutil.copy(path, backup_dir / path.name)
    print(f"[BACKUP] {backup_dir / path.name}")
    
    # Pattern 1: "Huna restaurant." - exact match
    old_pattern = 'return HttpResponseForbidden("Huna restaurant.")'
    
    if old_pattern in content:
        count = content.count(old_pattern)
        content = content.replace(old_pattern, REPLACEMENT)
        print(f"[OK] {file_path}: 'Huna restaurant.' → smart redirect ({count} matukio)")
        total_fixes += count
    
    # Save
    if content != original:
        path.write_text(content, encoding="utf-8")
        print(f"[SAVED] {file_path}")

print()
print("=" * 60)
print(f"JUMLA: {total_fixes} matukio yamebadilishwa")
print("=" * 60)