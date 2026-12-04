from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# Replace app_home
pattern = re.compile(
    r'def app_home\(request\):.*?(?=\n@require_http_methods|\n\ndef |\Z)',
    re.DOTALL
)

new_home = '''def app_home(request):
    """Smart entry point:
    - Logged-in customer → dashboard (PWA reopen case).
    - Guest → onboarding wizard.
    """
    from .models import CustomerAccount

    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        _sync_preference_from_account(request)
        return redirect("customer_app:dashboard")

    pref = _get_preference(request)
    return render(request, "core/customer_app/onboarding.html", {
        "is_logged_in": False,
        "form_data": {},
    })


'''

c = pattern.sub(new_home, c, count=1)
p.write_text(c, encoding="utf-8")
print("[OK] app_home: logged-in → dashboard (PWA reopen)")
