from pathlib import Path
import re

p = Path("core/views_signup.py")
c = p.read_text(encoding="utf-8")

# ─── Update signup_customer to handle `next` param ───
# Tafuta line ya redirect baada ya login
old = '''            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            messages.success(request, f"Karibu {acc.full_name}! Akaunti yako imeundwa.")
            return redirect("customer_app:dashboard")'''

new = '''            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            messages.success(request, f"Karibu {acc.full_name}! Akaunti yako imeundwa.")
            
            # Redirect kwa `next` kama imetolewa
            next_url = request.GET.get("next") or request.POST.get("next", "")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("customer_app:dashboard")'''

if old in c:
    c = c.replace(old, new, 1)
    print("[OK] signup_customer: redirect to next URL")
else:
    print("[WARN] signup_customer block not matched")

p.write_text(c, encoding="utf-8")
print("[OK] views_signup.py saved")
