"""Ongeza @ratelimit kwenye login, order_checkout, order_add."""
import re
from pathlib import Path

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")
orig = c

# Import
if "from django_ratelimit.decorators import ratelimit" not in c:
    # Ongeza baada ya imports za mwisho (django.contrib.auth...)
    anchor = "from django.contrib.auth.views import LoginView as BaseLoginView"
    if anchor in c:
        c = c.replace(
            anchor,
            anchor + "\nfrom django_ratelimit.decorators import ratelimit",
            1,
        )
        print("[OK] ratelimit import added")

# order_checkout — 10 POSTs per minute per IP
if "def order_checkout" in c and "@ratelimit" not in c.split("def order_checkout")[0][-200:]:
    c = re.sub(
        r'(?<!@ratelimit\([^)]*\)\n)def order_checkout\(request, token\):',
        "@ratelimit(key='ip', rate='10/m', method='POST', block=True)\ndef order_checkout(request, token):",
        c, count=1,
    )
    print("[OK] order_checkout ratelimited (10/m POST)")

# order_add — 30 POSTs per minute per IP
if "def order_add" in c and "@ratelimit" not in c.split("def order_add")[0][-200:]:
    c = re.sub(
        r'(?<!@ratelimit\([^)]*\)\n)def order_add\(request, token, item_id\):',
        "@ratelimit(key='ip', rate='30/m', method='POST', block=True)\ndef order_add(request, token, item_id):",
        c, count=1,
    )
    print("[OK] order_add ratelimited (30/m POST)")

# LoginView — rate limit using method_decorator
if "class LoginView(BaseLoginView)" in c and "method_decorator" not in c:
    anchor = "from django.contrib.auth.views import LoginView as BaseLoginView"
    if anchor in c and "from django.utils.decorators import method_decorator" not in c:
        c = c.replace(
            anchor,
            anchor + "\nfrom django.utils.decorators import method_decorator",
            1,
        )
        # Decorate the class
        c = c.replace(
            "class LoginView(BaseLoginView):",
            "@method_decorator(ratelimit(key='ip', rate='5/m', method='POST', block=True), name='post')\n"
            "class LoginView(BaseLoginView):",
            1,
        )
        print("[OK] LoginView ratelimited (5/m POST)")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("\n[OK] views.py saved")
else:
    print("\n[SKIP] no changes (already limited or patterns not found)")
