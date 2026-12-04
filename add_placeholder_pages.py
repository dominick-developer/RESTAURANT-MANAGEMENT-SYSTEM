from pathlib import Path

# Ongeza placeholder views
p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

if "def scan_qr(" not in c:
    c = c.rstrip() + '''

# ═══════════════════════════════════════════════════════════════
# PLACEHOLDER PAGES (Awamu zijazo)
# ═══════════════════════════════════════════════════════════════

def _placeholder(request, title, description, icon="🚧"):
    pref = _get_preference(request)
    return render(request, "core/customer_app/placeholder.html", {
        "preference": pref,
        "title": title,
        "description": description,
        "icon": icon,
    })


def scan_qr(request):
    return _placeholder(request, "Scan QR Code", "Kipengele hiki kinakuja hivi karibuni. Kwa sasa, unaweza kutumia camera ya simu kufungua link ya QR.", "📷")

def delivery_browse(request):
    return _placeholder(request, "Order Delivery", "Kipengele hiki kinakuja hivi karibuni. Tutakuwezesha kuagiza chakula ukiwa nyumbani.", "🛵")

def explore(request):
    return _placeholder(request, "Gundua Migahawa", "Orodha kamili ya migahawa inakuja hivi karibuni.", "🔍")

def my_orders(request):
    return _placeholder(request, "Oda Zangu", "Oda zote (hai na za nyuma) zinakuja hivi karibuni.", "📋")

def favorites(request):
    return _placeholder(request, "Vipendwa", "Vyakula na migahawa unayopenda vinakuja hivi karibuni.", "❤️")

def rewards(request):
    return _placeholder(request, "Rewards", "Rewards kamili na promotions zinakuja hivi karibuni.", "🎁")

def support(request):
    return _placeholder(request, "Msaada", "Tuma complaints, ripoti matatizo, au uliza maswali. Inakuja hivi karibuni.", "💬")
'''
    p.write_text(c, encoding="utf-8")
    print("[OK] Placeholder views added")
else:
    print("[SKIP] Placeholder views already exist")

# Ongeza URLs
p2 = Path("core/customer_app_urls.py")
c2 = p2.read_text(encoding="utf-8")

if "scan_qr" not in c2:
    old = '    path("order/<uuid:order_id>/reorder/", app.reorder, name="reorder"),'
    new = old + '''
    path("scan-qr/", app.scan_qr, name="scan_qr"),
    path("delivery/", app.delivery_browse, name="delivery_browse"),
    path("explore/", app.explore, name="explore"),
    path("my-orders/", app.my_orders, name="my_orders"),
    path("favorites/", app.favorites, name="favorites"),
    path("rewards/", app.rewards, name="rewards"),
    path("support/", app.support, name="support"),'''
    c2 = c2.replace(old, new, 1)
    p2.write_text(c2, encoding="utf-8")
    print("[OK] URLs added")
else:
    print("[SKIP] URLs already exist")
