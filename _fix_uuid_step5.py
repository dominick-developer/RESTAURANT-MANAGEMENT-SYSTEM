from pathlib import Path
import re

p = Path("core/views_customer_auth.py")
c = p.read_text(encoding="utf-8")

# Ensure login success redirects to dashboard
if 'return redirect("customer_app:dashboard")' in c and 'request.session["_auth_user_type"] = "customer"' not in c:
    # Add safety: mark session as customer
    old = 'login(request, acc, backend="core.auth_backends.MultiModelBackend")'
    new = '''login(request, acc, backend="core.auth_backends.MultiModelBackend")
            request.session["_auth_user_type"] = "customer"'''
    
    if old in c:
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] customer_login: session marked as customer")
    else:
        print("[SKIP] login call not found")
else:
    print("[SKIP] already handled or pattern not matched")

# Also mark customer_app save_onboarding
p2 = Path("core/views_customer_app.py")
c2 = p2.read_text(encoding="utf-8")

if 'request.session["_auth_user_type"]' not in c2 and 'is_logged_in' in c2:
    # Not critical - dashboard uses isinstance anyway
    print("[INFO] save_onboarding not needed (user is logged out after signup)")
