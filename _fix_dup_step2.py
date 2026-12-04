from pathlib import Path
import re

p = Path("core/views_signup.py")
c = p.read_text(encoding="utf-8")

# ─── 1. Add preference sync after account creation ───
old = '''            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            messages.success(request, f"Karibu {acc.full_name}! Akaunti yako imeundwa.")
            
            # Redirect kwa `next` kama imetolewa
            next_url = request.GET.get("next") or request.POST.get("next", "")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("customer_app:dashboard")'''

new = '''            # Sync CustomerAccount → CustomerPreference
            from .models import CustomerPreference
            if not request.session.session_key:
                request.session.create()
            sk = request.session.session_key
            CustomerPreference.objects.update_or_create(
                session_key=sk,
                defaults={
                    "full_name": acc.full_name,
                    "phone": acc.phone or "",
                    "language": acc.language or "sw",
                },
            )

            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            messages.success(request, f"Karibu {acc.full_name}! Akaunti yako imeundwa.")
            
            next_url = request.GET.get("next") or request.POST.get("next", "")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("customer_app:dashboard")'''

if old in c:
    c = c.replace(old, new, 1)
    print("[OK] signup_customer: creates CustomerPreference after account")
else:
    print("[WARN] signup success block not matched")

# ─── 2. Pre-fill form from existing CustomerPreference (GET) ───
old_get = '''    return render(request, "core/signup/customer.html")'''

new_get = '''    # Pre-fill kutoka session preference (kama mteja amefanya onboarding)
    from .models import CustomerPreference
    existing_pref = None
    if request.session.session_key:
        existing_pref = CustomerPreference.objects.filter(
            session_key=request.session.session_key
        ).first()

    prefill = {
        "full_name": existing_pref.full_name if existing_pref and existing_pref.full_name else "",
        "contact": existing_pref.phone if existing_pref and existing_pref.phone else "",
    }

    return render(request, "core/signup/customer.html", {"prefill": prefill})'''

if old_get in c:
    c = c.replace(old_get, new_get, 1)
    print("[OK] signup_customer: pre-fills from preference")
else:
    print("[WARN] GET return not matched")

p.write_text(c, encoding="utf-8")
print("[OK] views_signup.py saved")
