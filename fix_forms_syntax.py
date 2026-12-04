"""
Fix the double-comma syntax error in forms.py.
Only removes the extra leading comma on line 61 - does NOT touch field names.
"""
from pathlib import Path
import shutil
from datetime import datetime

path = Path("core/forms.py")

# Backup
backup_name = "backups_forms_{}.py".format(datetime.now().strftime("%Y%m%d_%H%M%S"))
shutil.copy(path, backup_name)
print("Backup: {}".format(backup_name))

content = path.read_text(encoding='utf-8')
lines = content.split('\n')

# Find line with the error pattern: starts with comma and whitespace
# Should be line 60 (index 60 = line 61)
fixed = False
for i, line in enumerate(lines):
    stripped = line.lstrip()
    if stripped.startswith(',') and i > 0:
        # Check if previous line ends with comma (double-comma)
        prev_line = lines[i - 1].rstrip()
        if prev_line.endswith(','):
            # Fix: remove the leading comma on this line
            indent = line[:len(line) - len(stripped)]
            # Remove the leading comma and following whitespace
            new_stripped = stripped[1:].lstrip()
            lines[i] = indent + new_stripped
            print("[FIXED] Line {}: removed leading comma".format(i + 1))
            print("  OLD: {}".format(line[:80]))
            print("  NEW: {}".format(lines[i][:80]))
            fixed = True

if fixed:
    path.write_text('\n'.join(lines), encoding='utf-8')
    print()
    print("forms.py imehifadhiwa")
else:
    print()
    print("Hakuna double-comma iliyopatikana - angalia manually")
    print("Muone lines 58-65 kwa mkono")