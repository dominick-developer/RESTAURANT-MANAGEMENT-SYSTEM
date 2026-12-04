from pathlib import Path

p = Path("core/views_customer_app.py")
lines = p.read_text(encoding="utf-8").split("\n")

# Onyesha mistari 11-20 kwa uhakika kabla ya fix
print("=== KABLA ===")
for i in range(10, min(20, len(lines))):
    print(f"{i+1:3}: {lines[i]}")

# ─── Ondoa mistari 13-15 (index 12,13,14 kwa 0-based) ───
# Hakikisha ni hizi:
bad_indices = []
for i, line in enumerate(lines):
    s = line.strip()
    if s in (
        "from django.core.paginator import Paginator",
        "from django.core.exceptions import FieldError",
        "from django.shortcuts import redirect",
    ):
        bad_indices.append(i)

print(f"\n[INFO] Mistari vibaya (0-based index): {bad_indices}")

# Ondoa kwa reverse ili index zisibadilike
for i in sorted(bad_indices, reverse=True):
    print(f"[REMOVE] Line {i+1}: {lines[i]}")
    del lines[i]

# ─── Tafuta line ya `)` inayofunga `from .models import (` ───
close_idx = None
for i, line in enumerate(lines):
    if line.strip() == ")":
        # Hakikisha ni baada ya `from .models import (`
        for j in range(i - 1, max(0, i - 5), -1):
            if "from .models import (" in lines[j]:
                close_idx = i
                break
        if close_idx is not None:
            break

if close_idx is None:
    print("[ERROR] Sikuipata `)` inayofunga `from .models import (`")
    raise SystemExit(1)

print(f"[OK] `)` ya .models import iko kwenye line {close_idx + 1}")

# ─── Weka imports sahihi baada ya `)` ───
imports_to_add = [
    "",
    "from django.core.paginator import Paginator",
    "from django.core.exceptions import FieldError",
]

# Angalia kama tayari zipo kwa usahihi (baada ya close_idx)
already_ok = all(
    imp.strip() in [l.strip() for l in lines[close_idx+1:close_idx+5]]
    for imp in imports_to_add if imp.strip()
)

if not already_ok:
    for k, imp in enumerate(imports_to_add):
        lines.insert(close_idx + 1 + k, imp)
    print("[OK] Imports zimewekwa baada ya line 17")
else:
    print("[SKIP] Imports tayari ziko baada ya `)`")

# ─── Hifadhi ───
p.write_text("\n".join(lines), encoding="utf-8")

print("\n=== BAADA ===")
new_lines = p.read_text(encoding="utf-8").split("\n")
for i in range(10, min(25, len(new_lines))):
    print(f"{i+1:3}: {new_lines[i]}")

print("\n[OK] views_customer_app.py imehifadhiwa")
