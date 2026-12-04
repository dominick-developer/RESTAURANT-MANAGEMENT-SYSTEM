from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")

def backup(path):
    p = Path(path)
    if p.exists():
        b = p.with_suffix(f".bak_{ts}.py")
        b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"[OK] Backup: {b.name}")

# ═══════════════════════════════════════════════════════════════
# 1. models.py — add daily_budget kwa CustomerPreference
# ═══════════════════════════════════════════════════════════════
p = Path("core/models.py")
backup(p)
c = p.read_text(encoding="utf-8")

if "daily_budget" in c:
    print("[SKIP] daily_budget tayari ipo")
else:
    old = '''    preferred_eat_time = models.TimeField(null=True, blank=True)
    language = models.CharField('''
    new = '''    preferred_eat_time = models.TimeField(null=True, blank=True)
    daily_budget = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Bajeti ya kila siku (TZS)")
    language = models.CharField('''
    if old in c:
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] models.py: daily_budget imeongezwa")
    else:
        print("[WARN] models.py: pattern haipo — angalia manually")

# ═══════════════════════════════════════════════════════════════
# 2. views_customer_app.py — replace scan_qr, my_orders + add scan_qr_process, settings_page
# ═══════════════════════════════════════════════════════════════
p = Path("core/views_customer_app.py")
backup(p)
lines = p.read_text(encoding="utf-8").split("\n")

# 2a. Replace scan_qr placeholder
sqr_start = None
for i, line in enumerate(lines):
    if line.strip() == "def scan_qr(request):":
        sqr_start = i
        break

if sqr_start is None:
    print("[WARN] Sikuipata def scan_qr — angalia manually")
elif "return _placeholder" not in lines[sqr_start + 1]:
    print(f"[SKIP] scan_qr sio placeholder tayari: {lines[sqr_start+1].strip()[:60]}")
else:
    new_sqr = '''def scan_qr(request):
    """Ukurasa wa kusoma QR (camera inaweza kuanza auto na ?auto=1)."""
    pref = _get_preference(request)
    return render(request, "core/customer_app/scan_qr.html", {"preference": pref})


def scan_qr_process(request):
    """Inapokea token ya QR kutoka POST."""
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
    lines = lines[:sqr_start] + new_sqr.split("\n") + lines[sqr_start + 2:]
    print("[OK] scan_qr replaced + scan_qr_process added")

# 2b. Replace my_orders placeholder
mo_start = None
for i, line in enumerate(lines):
    if line.strip() == "def my_orders(request):":
        mo_start = i
        break

if mo_start is None:
    print("[WARN] Sikuipata def my_orders — angalia manually")
elif "return _placeholder" not in lines[mo_start + 1]:
    print(f"[SKIP] my_orders sio placeholder tayari")
else:
    new_mo = '''def my_orders(request):
    """Ukurasa wa oda zote za mteja (filters + pagination)."""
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
    greeting = "Habari za asubuhi" if hour < 12 else ("Habari za mchana" if hour < 17 else "Habari za jioni")

    return render(request, "core/customer_app/my_orders.html", {
        "preference": pref, "page_obj": page_obj, "status_filter": status_filter,
        "counts": counts, "greeting": greeting, "active_count": counts["active"],
    })'''
    lines = lines[:mo_start] + new_mo.split("\n") + lines[mo_start + 2:]
    print("[OK] my_orders replaced")

# 2c. Add settings_page at end
c = "\n".join(lines)
if "def settings_page(" not in c:
    settings_view = '''

def settings_page(request):
    """Settings — ratiba ya kula, budget, account."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    if request.method == "POST":
        form_type = request.POST.get("form_type")

        if form_type == "schedule":
            pref.preferred_meal_type = request.POST.get("preferred_meal_type", "LUNCH")
            pref.preferred_eat_time = request.POST.get("preferred_eat_time") or None
            try:
                pref.daily_budget = Decimal(request.POST.get("daily_budget") or "0")
            except Exception:
                pref.daily_budget = Decimal("0")
            pref.save()
            messages.success(request, "✅ Ratiba ya kula imehifadhiwa!")

        elif form_type == "account":
            pref.full_name = request.POST.get("full_name", "").strip()
            pref.phone = request.POST.get("phone", "").strip()
            pref.language = request.POST.get("language", "sw")
            pref.save()
            messages.success(request, "✅ Akaunti imebadilishwa!")

        return redirect("customer_app:settings")

    hour = datetime.now().hour
    greeting = "Habari za asubuhi" if hour < 12 else ("Habari za mchana" if hour < 17 else "Habari za jioni")

    return render(request, "core/customer_app/settings.html", {
        "preference": pref, "greeting": greeting,
    })
'''
    c = c.rstrip() + settings_view
    print("[OK] settings_page imeongezwa")
else:
    print("[SKIP] settings_page tayari ipo")

p.write_text(c, encoding="utf-8")

# ═══════════════════════════════════════════════════════════════
# 3. customer_app_urls.py — add settings URL
# ═══════════════════════════════════════════════════════════════
p = Path("core/customer_app_urls.py")
backup(p)
c = p.read_text(encoding="utf-8")
if 'name="settings"' in c:
    print("[SKIP] settings URL tayari ipo")
else:
    # Add before the final ]
    if 'name="support"' in c:
        old = '    path("support/", app.support, name="support"),'
        new = '    path("support/", app.support, name="support"),\n    path("settings/", app.settings_page, name="settings"),'
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] settings URL imeongezwa")
    else:
        print("[WARN] Pattern support/ haipo — ongeza kwa mkono:")
        print('    path("settings/", app.settings_page, name="settings"),')

print("\n[OK] Backend changes complete")
