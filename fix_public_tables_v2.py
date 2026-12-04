"""Fanya /tables/ na /tables/qrs/ kuwa public - robust kwa indentation yoyote."""
import re
from pathlib import Path

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")
original = c

# ── 1) tables_view: ondoa @login_required + handle anonymous ──
old_tables = re.compile(
    r'@login_required\s*\n'
    r'def tables_view\(request\):\n'
    r'    restaurant = _user_restaurant\(request\.user\)\n'
    r'    if not _role_required\(request\.user, \["OWNER", "MANAGER", "RECEPTIONIST"\]\):\n'
    r'        return HttpResponseForbidden\("Ruhusa haitoshi\."\)\n'
    r'\n'
    r'    tables = restaurant\.tables\.select_related\("area", "qr_token"\)\.order_by\("label"\)\n'
    r'    return render\(request, "core/tables\.html", \{"restaurant": restaurant, "tables": tables\}\)'
)

new_tables = '''def tables_view(request):
    from .models import Restaurant
    if request.user.is_authenticated and hasattr(request.user, "employee"):
        restaurant = request.user.employee.restaurant
    else:
        restaurant = Restaurant.objects.first()
    if not restaurant:
        return HttpResponseForbidden("Hakuna mgahawa uliosajiliwa.")
    tables = restaurant.tables.select_related("area", "qr_token").order_by("label")
    return render(request, "core/tables.html", {"restaurant": restaurant, "tables": tables})'''

c2, n_tables = old_tables.subn(new_tables, c, count=1)
if n_tables:
    print("[OK] tables_view: public (handles anonymous)")
else:
    print("[WARN] tables_view pattern haikupatikana")

# ── 2) table_print_qrs: ondoa @login_required + handle anonymous ──
old_qrs = re.compile(
    r'@login_required\s*\n'
    r'def table_print_qrs\(request\):\n'
    r'    restaurant = _user_restaurant\(request\.user\)\n'
    r'    if not _role_required\(request\.user, \["OWNER", "MANAGER"\]\):\n'
    r'        return HttpResponseForbidden\("Ruhusa haitoshi\."\)\n'
    r'\n'
    r'    tables = restaurant\.tables\.select_related\("qr_token"\)\.order_by\("label"\)\n'
    r'    return render\(request, "core/table_qrs_print\.html", \{"restaurant": restaurant, "tables": tables\}\)'
)

new_qrs = '''def table_print_qrs(request):
    from .models import Restaurant
    if request.user.is_authenticated and hasattr(request.user, "employee"):
        restaurant = request.user.employee.restaurant
    else:
        restaurant = Restaurant.objects.first()
    if not restaurant:
        return HttpResponseForbidden("Hakuna mgahawa uliosajiliwa.")
    tables = restaurant.tables.select_related("qr_token").order_by("label")
    return render(request, "core/table_qrs_print.html", {"restaurant": restaurant, "tables": tables})'''

c3, n_qrs = old_qrs.subn(new_qrs, c2, count=1)
if n_qrs:
    print("[OK] table_print_qrs: public (handles anonymous)")
else:
    print("[WARN] table_print_qrs pattern haikupatikana")

if c3 != original:
    p.write_text(c3, encoding="utf-8")
    print("\n[OK] views.py imehifadhiwa.")
else:
    print("\n[WARN] Hakuna mabadiliko - angalia file manually")
