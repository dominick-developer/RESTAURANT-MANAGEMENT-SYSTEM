from pathlib import Path
from datetime import datetime

# ═══════════════════════════════════════════════════════════════
# STEP 1: Backup
# ═══════════════════════════════════════════════════════════════
ts = datetime.now().strftime("%Y%m%d_%H%M%S")

for fname in ["core/views_customer_app.py", "core/customer_app_urls.py"]:
    p = Path(fname)
    if p.exists():
        backup = p.with_suffix(f".bak_{ts}.py")
        backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"[OK] Backup: {backup.name}")

# ═══════════════════════════════════════════════════════════════
# STEP 2: Replace scan_qr placeholder + add scan_qr_process view
# ═══════════════════════════════════════════════════════════════
p = Path("core/views_customer_app.py")
lines = p.read_text(encoding="utf-8").split("\n")

# Find scan_qr placeholder (2 lines: def + return)
scan_qr_start = None
for i, line in enumerate(lines):
    if line.strip() == "def scan_qr(request):":
        scan_qr_start = i
        break

if scan_qr_start is None:
    print("[ERROR] Sikuipata `def scan_qr(request):`")
    raise SystemExit(1)

# Verify line after is return _placeholder
next_line = lines[scan_qr_start + 1].strip() if scan_qr_start + 1 < len(lines) else ""
if not next_line.startswith("return _placeholder"):
    print(f"[ERROR] Baada ya def scan_qr sio _placeholder: {next_line[:80]}")
    raise SystemExit(1)

new_scan_qr_block = '''def scan_qr(request):
    """Ukurasa wa kusoma QR code ya meza (camera + manual entry)."""
    pref = _get_preference(request)
    return render(request, "core/customer_app/scan_qr.html", {
        "preference": pref,
    })


def scan_qr_process(request):
    """Inapokea token ya QR (POST) na kumpeleka mteja kwenye menu ya meza."""
    from .models import TableQrToken

    if request.method != "POST":
        return redirect("customer_app:scan_qr")

    token = (request.POST.get("token") or "").strip()
    if not token:
        messages.error(request, "QR code tupu. Jaribu tena.")
        return redirect("customer_app:scan_qr")

    if token.startswith("http://") or token.startswith("https://"):
        return redirect(token)

    try:
        qr = TableQrToken.objects.get(token=token, active=True)
    except TableQrToken.DoesNotExist:
        messages.error(request, "QR code si sahihi au imepitwa na muda.")
        return redirect("customer_app:scan_qr")

    return redirect("order_menu", token=qr.token)'''

# Replace lines 420-421 (scan_qr_start and scan_qr_start+1)
new_lines = lines[:scan_qr_start] + new_scan_qr_block.split("\n") + lines[scan_qr_start + 2:]
lines = new_lines
print("[OK] scan_qr placeholder → real view + scan_qr_process imeongezwa")

# ═══════════════════════════════════════════════════════════════
# STEP 3: Replace my_orders placeholder
# ═══════════════════════════════════════════════════════════════
my_orders_start = None
for i, line in enumerate(lines):
    if line.strip() == "def my_orders(request):":
        my_orders_start = i
        break

if my_orders_start is None:
    print("[ERROR] Sikuipata `def my_orders(request):`")
    raise SystemExit(1)

next_line = lines[my_orders_start + 1].strip() if my_orders_start + 1 < len(lines) else ""
if not next_line.startswith("return _placeholder"):
    print(f"[ERROR] Baada ya def my_orders sio _placeholder: {next_line[:80]}")
    raise SystemExit(1)

new_my_orders_block = '''def my_orders(request):
    """Ukurasa kamili wa oda zote za mteja, na filters + pagination."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    all_orders = Order.objects.none()
    if pref.phone:
        all_orders = Order.objects.filter(
            customer_phone=pref.phone
        ).select_related("restaurant").prefetch_related("items").order_by("-created_at")

    status_filter = (request.GET.get("status") or "all").lower()
    qs = all_orders
    if status_filter == "active":
        qs = qs.exclude(status__in=["COMPLETED", "CANCELLED", "SERVED"])
    elif status_filter == "completed":
        qs = qs.filter(status__in=["COMPLETED", "SERVED"])
    elif status_filter == "cancelled":
        qs = qs.filter(status="CANCELLED")

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    counts = {
        "all": all_orders.count(),
        "active": all_orders.exclude(status__in=["COMPLETED", "CANCELLED", "SERVED"]).count(),
        "completed": all_orders.filter(status__in=["COMPLETED", "SERVED"]).count(),
        "cancelled": all_orders.filter(status="CANCELLED").count(),
    }

    hour = datetime.now().hour
    if hour < 12:
        greeting = "Habari za asubuhi"
    elif hour < 17:
        greeting = "Habari za mchana"
    else:
        greeting = "Habari za jioni"

    return render(request, "core/customer_app/my_orders.html", {
        "preference": pref,
        "page_obj": page_obj,
        "status_filter": status_filter,
        "counts": counts,
        "greeting": greeting,
        "active_count": counts["active"],
    })'''

lines = lines[:my_orders_start] + new_my_orders_block.split("\n") + lines[my_orders_start + 2:]

p.write_text("\n".join(lines), encoding="utf-8")
print("[OK] my_orders placeholder → real view")

# ═══════════════════════════════════════════════════════════════
# STEP 4: Add URLs to customer_app_urls.py
# ═══════════════════════════════════════════════════════════════
p2 = Path("core/customer_app_urls.py")
c2 = p2.read_text(encoding="utf-8")

adds = []

# scan-qr/process/ — lazima iwe KABLA ya scan-qr/ kwa usalama (specific first)
if 'name="scan_qr_process"' not in c2:
    adds.append(('    path("scan-qr/process/", app.scan_qr_process, name="scan_qr_process"),',
                 '    path("scan-qr/", app.scan_qr, name="scan_qr"),'))

# reorder — required by my_orders.html template
if 'name="reorder"' not in c2:
    adds.append(('    path("order/<uuid:order_id>/reorder/", app.reorder, name="reorder"),',
                 '    path("order/<uuid:order_id>/success/", app.order_success, name="order_success"),'))

for new_line, anchor in adds:
    if anchor in c2:
        c2 = c2.replace(anchor, new_line + "\n" + anchor, 1)
        print(f"[OK] URL imeongezwa: {new_line.strip()}")
    else:
        print(f"[WARN] Anchor haipo: {anchor.strip()[:60]}")
        print(f"       Ongeza kwa mkono: {new_line.strip()}")

p2.write_text(c2, encoding="utf-8")
print("[OK] customer_app_urls.py imehifadhiwa")
