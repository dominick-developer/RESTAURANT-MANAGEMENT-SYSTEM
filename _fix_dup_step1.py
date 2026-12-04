from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# ─── 1. Replace _get_preference + add _sync_preference_from_account ───
old_get_pref = '''def _get_preference(request):
    sk = _get_or_create_session(request)
    return CustomerPreference.objects.filter(session_key=sk).first()'''

new_get_pref = '''def _sync_preference_from_account(request):
    """Copy CustomerAccount → CustomerPreference (session), kama mteja ameingia."""
    from .models import CustomerAccount
    if not request.user.is_authenticated or not isinstance(request.user, CustomerAccount):
        return None

    sk = _get_or_create_session(request)
    pref, _ = CustomerPreference.objects.update_or_create(
        session_key=sk,
        defaults={
            "full_name": request.user.full_name,
            "phone": request.user.phone or "",
            "language": request.user.language or "sw",
        },
    )
    return pref


def _get_preference(request):
    """Priority: logged-in account → session preference."""
    from .models import CustomerAccount
    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        return _sync_preference_from_account(request)

    sk = _get_or_create_session(request)
    return CustomerPreference.objects.filter(session_key=sk).first()'''

if old_get_pref in c:
    c = c.replace(old_get_pref, new_get_pref, 1)
    print("[OK] _get_preference updated (sync from account)")
else:
    print("[WARN] _get_preference pattern not matched")

# ─── 2. Update app_home to skip onboarding if logged in ───
old_app_home = '''def app_home(request):
    """Kama hana preference → onboarding. Kama ana → dashboard."""
    pref = _get_preference(request)
    if pref and pref.full_name:
        return redirect("customer_app:dashboard")
    return render(request, "core/customer_app/onboarding.html")'''

new_app_home = '''def app_home(request):
    """Kama logged-in customer → dashboard moja kwa moja.
    Kama guest na ana preference → dashboard.
    La sivyo → onboarding."""
    from .models import CustomerAccount

    # Logged-in customer → skip onboarding kabisa
    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        _sync_preference_from_account(request)
        return redirect("customer_app:dashboard")

    # Guest: check session preference
    pref = _get_preference(request)
    if pref and pref.full_name:
        return redirect("customer_app:dashboard")

    return render(request, "core/customer_app/onboarding.html")'''

if old_app_home in c:
    c = c.replace(old_app_home, new_app_home, 1)
    print("[OK] app_home skips onboarding for logged-in customers")
else:
    print("[WARN] app_home pattern not matched")

p.write_text(c, encoding="utf-8")
print("[OK] views_customer_app.py saved")
