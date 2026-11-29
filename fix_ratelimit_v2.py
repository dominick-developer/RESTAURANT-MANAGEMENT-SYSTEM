"""Ongeza @ratelimit kwenye views 3 - bila regex lookbehind."""
from pathlib import Path

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")
orig = c
changes = []

def add_decorator(c, func_sig, decorator, tag):
    """Add decorator before func_sig if not already present."""
    if decorator in c:
        return c, f"[SKIP] {tag}: already has ratelimit"
    if func_sig not in c:
        return c, f"[WARN] {tag}: function not found"
    c = c.replace(func_sig, decorator + "\n" + func_sig, 1)
    return c, f"[OK] {tag}: ratelimited"

# order_checkout — 10 POST/min per IP
c, msg = add_decorator(
    c,
    "def order_checkout(request, token):",
    "@ratelimit(key='ip', rate='10/m', method='POST', block=True)",
    "order_checkout",
)
changes.append(msg)

# order_add — 30 POST/min per IP
c, msg = add_decorator(
    c,
    "def order_add(request, token, item_id):",
    "@ratelimit(key='ip', rate='30/m', method='POST', block=True)",
    "order_add",
)
changes.append(msg)

# LoginView — 5 POST/min per IP
if "@method_decorator(ratelimit" in c:
    changes.append("[SKIP] LoginView: already ratelimited")
elif "class LoginView(BaseLoginView):" in c:
    c = c.replace(
        "class LoginView(BaseLoginView):",
        "@method_decorator(ratelimit(key='ip', rate='5/m', method='POST', block=True), name='post')\n"
        "class LoginView(BaseLoginView):",
        1,
    )
    changes.append("[OK] LoginView: ratelimited (5/m)")
else:
    changes.append("[WARN] LoginView: class not found")

# Ensure imports
if "from django.utils.decorators import method_decorator" not in c:
    anchor = "from django.contrib.auth.views import LoginView as BaseLoginView"
    if anchor in c:
        c = c.replace(
            anchor,
            anchor + "\nfrom django.utils.decorators import method_decorator",
            1,
        )
        changes.append("[OK] method_decorator import added")

for m in changes:
    print(m)

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("\n[OK] views.py saved")
else:
    print("\n[SKIP] no changes")
