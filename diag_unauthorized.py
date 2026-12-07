from pathlib import Path
import re

print("=" * 70)
print("DIAGNOSTIC: 'Huna restaurant' ERROR")
print("=" * 70)

# Tafuta views zinazosema "Huna restaurant"
for py_file in Path("core").glob("*.py"):
    if "__pycache__" in str(py_file) or ".bak" in str(py_file):
        continue
    try:
        content = py_file.read_text(encoding="utf-8")
        if "Huna restaurant" in content or "Huna mgahawa" in content:
            print(f"\n📁 {py_file.name}:")
            lines = content.split("\n")
            for i, line in enumerate(lines, 1):
                if "Huna restaurant" in line or "Huna mgahawa" in line:
                    # Onyesha context (mistari 3 kabla + 3 baada)
                    start = max(0, i - 4)
                    end = min(len(lines), i + 2)
                    for j in range(start, end):
                        marker = " >>> " if j == i - 1 else "     "
                        print(f"{marker}{j+1:4}: {lines[j]}")
                    print()
    except Exception:
        pass

# Onyesha _user_restaurant helper
print("\n" + "=" * 70)
print("HELPER: _user_restaurant")
print("=" * 70)
views_path = Path("core/views.py")
if views_path.exists():
    content = views_path.read_text(encoding="utf-8")
    match = re.search(r'def _user_restaurant\([^)]*\):.*?(?=\ndef |\Z)', content, re.DOTALL)
    if match:
        print(match.group(0)[:500])