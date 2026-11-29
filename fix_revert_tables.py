"""Rudisha tables_view + table_print_qrs kuwa staff-only."""
import re
from pathlib import Path

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")
orig = c

# ── tables_view: rudisha @login_required + role check ──
tables_pattern = re.compile(
    r'(?:^@login_required\s*\n)?^def tables_view\(request\):\n'
    r'(?:    .*\n)+?'
    r'    return render\(request, "core/tables\.html", \{"restaurant": restaurant, "tables": tables\}\)',
    re.MULTILINE,
)
tables_new = (
    '@login_required\n'
    'def tables_view(request):\n'
    '    restaurant = _user_restaurant(request.user)\n'
    '    if not _role_required(request.user, ["OWNER", "MANAGER", "RECEPTIONIST"]):\n'
    '        return HttpResponseForbidden("Ruhusa haitoshi.")\n'
    '\n'
    '    tables = restaurant.tables.select_related("area", "qr_token").order_by("label")\n'
    '    return render(request, "core/tables.html", {"restaurant": restaurant, "tables": tables})'
)
c2, n1 = tables_pattern.subn(tables_new, c, count=1)
print(f"[{'OK' if n1 else 'WARN'}] tables_view: {'staff-only' if n1 else 'pattern not found'}")

# ── table_print_qrs: rudisha @login_required + role check ──
qrs_pattern = re.compile(
    r'(?:^@login_required\s*\n)?^def table_print_qrs\(request\):\n'
    r'(?:    .*\n)+?'
    r'    return render\(request, "core/table_qrs_print\.html", \{"restaurant": restaurant, "tables": tables\}\)',
    re.MULTILINE,
)
qrs_new = (
    '@login_required\n'
    'def table_print_qrs(request):\n'
    '    restaurant = _user_restaurant(request.user)\n'
    '    if not _role_required(request.user, ["OWNER", "MANAGER"]):\n'
    '        return HttpResponseForbidden("Ruhusa haitoshi.")\n'
    '\n'
    '    tables = restaurant.tables.select_related("qr_token").order_by("label")\n'
    '    return render(request, "core/table_qrs_print.html", {"restaurant": restaurant, "tables": tables})'
)
c3, n2 = qrs_pattern.subn(qrs_new, c2, count=1)
print(f"[{'OK' if n2 else 'WARN'}] table_print_qrs: {'staff-only' if n2 else 'pattern not found'}")

if c3 != orig:
    p.write_text(c3, encoding="utf-8")
    print("\n[OK] views.py imehifadhiwa")
else:
    print("\n[WARN] Hakuna mabadiliko — angalia file manually")
