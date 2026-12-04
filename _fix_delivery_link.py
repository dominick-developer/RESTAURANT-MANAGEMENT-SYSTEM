from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")

# ═══════════════════════════════════════════════════════════════
# 1. Replace delivery_browse placeholder → redirect to order_now
# ═══════════════════════════════════════════════════════════════
p = Path("core/views_customer_app.py")
b = p.with_suffix(f".bak_{ts}.py")
b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
print(f"[OK] Backup: {b.name}")

c = p.read_text(encoding="utf-8")

old = '''def delivery_browse(request):
    return _placeholder(request, "Order Delivery", "Kipengele hiki kinakuja hivi karibuni. Tutakuwezesha kuagiza chakula ukiwa nyumbani.", "🛵")'''

new = '''def delivery_browse(request):
    """Legacy alias — inaelekeza kwenye Order Now choice page."""
    return redirect("customer_app:order_now")'''

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] delivery_browse → redirect to order_now")
else:
    # Jaribu detect kwa placeholder variant yoyote
    import re
    pattern = re.compile(r'def delivery_browse\(request\):\s*\n\s*return _placeholder\([^\n]+\)')
    if pattern.search(c):
        c = pattern.sub(new, c, count=1)
        p.write_text(c, encoding="utf-8")
        print("[OK] delivery_browse (regex) → redirect to order_now")
    else:
        print("[WARN] Sikuipata delivery_browse view — angalia manually")

# ═══════════════════════════════════════════════════════════════
# 2. Badilisha references kwenye templates:
#    delivery_browse → order_now
# ═══════════════════════════════════════════════════════════════
templates_to_fix = [
    "templates/core/customer_app/partials/_sidebar.html",
    "templates/core/customer_app/dashboard.html",
    "templates/core/customer_app/settings.html",
]

for tpl in templates_to_fix:
    tp = Path(tpl)
    if not tp.exists():
        print(f"[SKIP] {tpl} haipo")
        continue
    content = tp.read_text(encoding="utf-8")
    if "customer_app:delivery_browse" not in content:
        print(f"[SKIP] {tpl} — hakuna delivery_browse")
        continue
    # Backup
    tb = tp.with_suffix(f".bak_{ts}.html")
    tb.write_text(content, encoding="utf-8")
    # Replace
    new_content = content.replace(
        "{% url 'customer_app:delivery_browse' %}",
        "{% url 'customer_app:order_now' %}"
    )
    tp.write_text(new_content, encoding="utf-8")
    count = content.count("customer_app:delivery_browse")
    print(f"[OK] {tpl}: {count} reference(s) → order_now")

print("\n[OK] Fix imekamilika. Restart server kisha hard refresh browser.")
