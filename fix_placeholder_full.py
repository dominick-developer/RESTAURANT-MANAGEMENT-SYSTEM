"""Fixer: hakikisha views + URLs + template za placeholder zipo."""
from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# 1. VIEWS
# ═══════════════════════════════════════════════════════════════
p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# Hakikisha imports
if "from django.shortcuts import render" in c and "from django.shortcuts import render, get_object_or_404" not in c:
    c = c.replace(
        "from django.shortcuts import render",
        "from django.shortcuts import render, get_object_or_404",
        1,
    )

views_to_add = {
    "scan_qr": ("scan_qr", "Scan QR Code", "Kipengele hiki kinakuja hivi karibuni. Kwa sasa, unaweza kutumia camera ya simu kufungua link ya QR.", "📷"),
    "delivery_browse": ("delivery_browse", "Order Delivery", "Kipengele hiki kinakuja hivi karibuni. Tutakuwezesha kuagiza chakula ukiwa nyumbani.", "🛵"),
    "explore": ("explore", "Gundua Migahawa", "Orodha kamili ya migahawa inakuja hivi karibuni.", "🔍"),
    "my_orders": ("my_orders", "Oda Zangu", "Oda zote (hai na za nyuma) zinakuja hivi karibuni.", "📋"),
    "favorites": ("favorites", "Vipendwa", "Vyakula na migahawa unayopenda vinakuja hivi karibuni.", "❤️"),
    "rewards": ("rewards", "Rewards", "Rewards kamili na promotions zinakuja hivi karibuni.", "🎁"),
    "support": ("support", "Msaada", "Tuma complaints, ripoti matatizo, au uliza maswali. Inakuja hivi karibuni.", "💬"),
}

# Ongeza _placeholder helper (kama haipo)
if "def _placeholder(" not in c:
    helper = '''

# ═══════════════════════════════════════════════════════════════
# PLACEHOLDER PAGES
# ═══════════════════════════════════════════════════════════════

def _placeholder(request, title, description, icon="🚧"):
    pref = _get_preference(request)
    return render(request, "core/customer_app/placeholder.html", {
        "preference": pref,
        "title": title,
        "description": description,
        "icon": icon,
    })

'''
    c = c.rstrip() + helper

# Ongeza kila view (kama haipo)
for func_name, (fname, title, desc, icon) in views_to_add.items():
    if f"def {fname}(" not in c:
        block = f'''

def {fname}(request):
    return _placeholder(request, "{title}", "{desc}", "{icon}")
'''
        c = c.rstrip() + block
        print(f"[OK] View: {fname}()")

p.write_text(c, encoding="utf-8")
print("[OK] views_customer_app.py imehifadhiwa")

# ═══════════════════════════════════════════════════════════════
# 2. URLS
# ═══════════════════════════════════════════════════════════════
p2 = Path("core/customer_app_urls.py")
c2 = p2.read_text(encoding="utf-8")

urls_to_add = [
    ("scan_qr", "scan-qr/"),
    ("delivery_browse", "delivery/"),
    ("explore", "explore/"),
    ("my_orders", "my-orders/"),
    ("favorites", "favorites/"),
    ("rewards", "rewards/"),
    ("support", "support/"),
]

# Tafuta `]` ya mwisho (mwisho wa urlpatterns)
if "urlpatterns = [" in c2:
    # Ongeza kila URL kama haipo
    missing_lines = []
    for name, path in urls_to_add:
        if f'name="{name}"' not in c2:
            missing_lines.append(f'    path("{path}", app.{name}, name="{name}"),')
    
    if missing_lines:
        # Ingiza kabla ya `]` ya mwisho
        idx = c2.rfind("]")
        insert = "\n".join(missing_lines) + "\n"
        c2 = c2[:idx] + insert + c2[idx:]
        p2.write_text(c2, encoding="utf-8")
        print(f"[OK] URLs added: {len(missing_lines)}")
        for line in missing_lines:
            print(f"     {line.strip()}")
    else:
        print("[SKIP] URLs zote zipo tayari")

# ═══════════════════════════════════════════════════════════════
# 3. TEMPLATE
# ═══════════════════════════════════════════════════════════════
tp = Path("templates/core/customer_app/placeholder.html")
if tp.exists():
    print("[SKIP] placeholder.html ipo tayari")
else:
    tp.parent.mkdir(parents=True, exist_ok=True)
    tp.write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ title }} — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen flex flex-col">

<header class="bg-white shadow-sm p-4 flex items-center gap-3">
    <a href="{% url 'customer_app:dashboard' %}" class="text-orange-600 font-bold text-xl">←</a>
    <h1 class="font-extrabold text-gray-900">{{ title }}</h1>
</header>

<main class="flex-1 flex flex-col items-center justify-center p-8 text-center">
    <div class="text-8xl mb-6">{{ icon }}</div>
    <h2 class="text-2xl font-black text-gray-900 mb-3">{{ title }}</h2>
    <p class="text-gray-600 max-w-sm mb-6">{{ description }}</p>
    <span class="inline-block bg-orange-100 text-orange-700 font-bold text-sm px-4 py-2 rounded-full">
        🚧 Inakuja hivi karibuni
    </span>
    <a href="{% url 'customer_app:dashboard' %}" class="mt-8 text-orange-600 font-bold text-sm hover:underline">
        ← Rudi Nyumbani
    </a>
</main>

</body>
</html>''', encoding="utf-8")
    print("[OK] placeholder.html imeundwa")
