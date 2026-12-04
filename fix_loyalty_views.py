from pathlib import Path
import re
p = Path("core/views_customer.py")
c = p.read_text(encoding="utf-8")

if "loyalty = LoyaltyAccount" in c:
    print("[SKIP] order_track already updated")
    exit(0)

if "def order_track(" not in c:
    print("[WARN] order_track function NOT found in views_customer.py")
    exit(1)

match = re.search(r"def order_track\([^)]*\):.*?(?=\ndef |\Z)", c, re.DOTALL)
if match:
    print("[INFO] Current order_track:")
    print(match.group(0)[:300])
    print("---")

new = "def order_track(request, order_id):\n    from .models import LoyaltyAccount\n    order = get_object_or_404(Order, id=order_id)\n    loyalty = None\n    if order.customer_phone:\n        loyalty = LoyaltyAccount.objects.filter(restaurant=order.restaurant, phone_number=order.customer_phone).first()\n    return render(request, \"core/order_track.html\", {\"order\": order, \"loyalty\": loyalty})\n"

pat = r"def order_track\(request, order_id\):.*?return render\(request, .core/order_track.html., \{[^}]*\}\)"
c2 = re.sub(pat, new, c, flags=re.DOTALL)

if c2 != c:
    p.write_text(c2, encoding="utf-8")
    print("[OK] order_track updated with loyalty")
else:
    print("[WARN] Pattern did not match - paste current function above")
