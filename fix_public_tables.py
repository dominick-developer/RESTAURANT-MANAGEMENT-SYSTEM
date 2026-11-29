"""Ondoa @login_required kwenye tables_view na table_print_qrs."""
from pathlib import Path

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")
original = c
changes = []

# 1) Ondoa @login_required kwenye tables_view
old_tables = '    @login_required\n    def tables_view(request):'
new_tables = '    def tables_view(request):'
if old_tables in c:
    c = c.replace(old_tables, new_tables, 1)
    changes.append("tables_view: @login_required removed")
elif new_tables in c:
    changes.append("tables_view: already public")
else:
    print("[WARN] tables_view pattern not found - inspect manually")

# 2) Ondoa @login_required kwenye table_print_qrs
old_qrs = '    @login_required\n    def table_print_qrs(request):'
new_qrs = '    def table_print_qrs(request):'
if old_qrs in c:
    c = c.replace(old_qrs, new_qrs, 1)
    changes.append("table_print_qrs: @login_required removed")
elif new_qrs in c:
    changes.append("table_print_qrs: already public")
else:
    print("[WARN] table_print_qrs pattern not found - inspect manually")

if c != original:
    p.write_text(c, encoding="utf-8")
    print("[OK] views.py updated:")
    for ch in changes:
        print("     -", ch)
else:
    print("[SKIP] No changes needed (already public?)")
