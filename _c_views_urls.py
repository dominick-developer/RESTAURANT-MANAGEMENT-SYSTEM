from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")

# ═══════════════════════════════════════════════════════════════
# 1. Add my_location view
# ═══════════════════════════════════════════════════════════════
p = Path("core/views_customer_app.py")
b = p.with_suffix(f".bak_{ts}.py")
b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
print(f"[OK] Backup: {b.name}")

c = p.read_text(encoding="utf-8")

if "def my_location(" in c:
    print("[SKIP] my_location tayari ipo")
else:
    view = '''

def my_location(request):
    """Ukurasa wa kuweka mahali pa mteja (GPS au address)."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    if request.method == "POST":
        address = (request.POST.get("saved_address") or "").strip()
        lat_raw = request.POST.get("lat")
        lng_raw = request.POST.get("lng")

        pref.saved_address = address

        if lat_raw and lng_raw:
            try:
                pref.saved_latitude = Decimal(lat_raw)
                pref.saved_longitude = Decimal(lng_raw)
            except Exception:
                pass
        else:
            # Kama hana GPS, acha zilizopo
            pass

        pref.save()
        messages.success(request, "✅ Mahali pako pamehifadhiwa!")
        return redirect("customer_app:my_location")

    hour = datetime.now().hour
    greeting = "Habari za asubuhi" if hour < 12 else ("Habari za mchana" if hour < 17 else "Habari za jioni")

    return render(request, "core/customer_app/my_location.html", {
        "preference": pref,
        "greeting": greeting,
    })
'''
    c = c.rstrip() + view
    p.write_text(c, encoding="utf-8")
    print("[OK] my_location view imeongezwa")

# ═══════════════════════════════════════════════════════════════
# 2. Add URL
# ═══════════════════════════════════════════════════════════════
p = Path("core/customer_app_urls.py")
b = p.with_suffix(f".bak_{ts}.py")
b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
c = p.read_text(encoding="utf-8")

if 'name="my_location"' in c:
    print("[SKIP] my_location URL tayari ipo")
else:
    # Insert after settings
    if 'name="settings"' in c:
        old = '    path("settings/", app.settings_page, name="settings"),'
        new = '    path("settings/", app.settings_page, name="settings"),\n    path("my-location/", app.my_location, name="my_location"),'
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] my_location URL imeongezwa")
    else:
        print("[WARN] settings URL haipo — ongeza kwa mkono: path('my-location/', app.my_location, name='my_location'),")
