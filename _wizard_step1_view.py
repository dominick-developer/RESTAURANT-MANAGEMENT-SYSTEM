from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# ─── 1. Replace app_home ───
old_home = re.compile(
    r'def app_home\(request\):.*?(?=\n@require_http_methods|\n\ndef |\Z)',
    re.DOTALL
)

new_home = '''def app_home(request):
    """Show onboarding wizard unless logged in."""
    from .models import CustomerAccount

    # Logged-in customer → dashboard
    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        _sync_preference_from_account(request)
        return redirect("customer_app:dashboard")

    pref = _get_preference(request)
    return render(request, "core/customer_app/onboarding.html", {
        "is_logged_in": False,
        "form_data": {},
    })


'''

c = old_home.sub(new_home, c, count=1)
print("[OK] app_home updated")

# ─── 2. Replace save_onboarding ───
old_save = re.compile(
    r'@require_http_methods\(\["POST"\]\)\ndef save_onboarding\(request\):.*?(?=\n@require_http_methods|\n\ndef |\Z)',
    re.DOTALL
)

new_save = '''@require_http_methods(["POST"])
def save_onboarding(request):
    """Multi-step onboarding: create CustomerAccount + preferences."""
    from .models import CustomerAccount
    from django.contrib.auth import login

    is_logged_in = request.user.is_authenticated and isinstance(request.user, CustomerAccount)

    full_name = request.POST.get("full_name", "").strip()
    phone = request.POST.get("phone", "").strip()
    meal_type = request.POST.get("preferred_meal_type", "LUNCH")
    eat_time = request.POST.get("preferred_eat_time") or None
    language = request.POST.get("language", "sw")
    next_url = request.POST.get("next", "").strip()

    errors = []
    error_step = 1

    if not full_name:
        errors.append("Jina kamili linahitajika.")
        error_step = min(error_step, 1)

    # Validate username/password (guests only)
    username = ""
    password = ""
    if not is_logged_in:
        username = request.POST.get("username", "").strip().lower()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        if not username:
            errors.append("Jina la kuingia linahitajika.")
            error_step = min(error_step, 3) if error_step == 1 else 3
        elif len(username) < 3:
            errors.append("Jina la kuingia liwe angalau herufi 3.")
            error_step = 3
        elif not all(ch.isalnum() or ch in "._" for ch in username):
            errors.append("Jina la kuingia litumie herufi, namba, dot au underscore tu.")
            error_step = 3
        elif CustomerAccount.objects.filter(username=username).exists():
            errors.append("Jina la kuingia tayari linatumika. Chagua lingine.")
            error_step = 3

        if not password:
            errors.append("Neno la siri linahitajika.")
            if error_step != 3:
                error_step = 4
        elif len(password) < 8:
            errors.append("Neno la siri liwe angalau herufi 8.")
            error_step = 4
        elif password != password2:
            errors.append("Maneno ya siri hayafanani.")
            error_step = 4

        if phone and CustomerAccount.objects.filter(phone=phone).exists():
            errors.append("Namba hii ya simu tayari inatumika.")
            error_step = 2

    # On error: re-render with form data preserved
    if errors:
        for e in errors:
            messages.error(request, e)
        return render(request, "core/customer_app/onboarding.html", {
            "is_logged_in": is_logged_in,
            "form_data": request.POST,
            "error_step": error_step,
            "show_errors": True,
        })

    # ── Create or update account ──
    try:
        if is_logged_in:
            acc = request.user
            acc.full_name = full_name or acc.full_name
            if phone:
                acc.phone = phone
            acc.language = language
            acc.save()
        else:
            acc = CustomerAccount.objects.create(
                username=username,
                full_name=full_name,
                phone=phone or None,
                is_active=True,
            )
            acc.set_password(password)
            acc.save()
    except Exception as e:
        messages.error(request, f"Hitilafu: {str(e)}")
        return render(request, "core/customer_app/onboarding.html", {
            "is_logged_in": is_logged_in,
            "form_data": request.POST,
            "error_step": 1,
        })

    # ── Save preferences ──
    sk = _get_or_create_session(request)
    CustomerPreference.objects.update_or_create(
        session_key=sk,
        defaults={
            "full_name": full_name,
            "phone": phone,
            "preferred_meal_type": meal_type,
            "preferred_eat_time": eat_time,
            "language": language,
        },
    )

    # ── Login ──
    if not is_logged_in:
        login(request, acc, backend="core.auth_backends.MultiModelBackend")

    messages.success(request, f"Karibu {acc.full_name}! 🎉")

    # Respect `next` (from checkout)
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect("customer_app:dashboard")


'''

c = old_save.sub(new_save, c, count=1)
print("[OK] save_onboarding updated (creates account)")

p.write_text(c, encoding="utf-8")
print("[OK] views_customer_app.py saved")
