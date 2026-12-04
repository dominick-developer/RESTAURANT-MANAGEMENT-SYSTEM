from pathlib import Path
import re

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# Tafuta block ya save_onboarding na replace
pattern = re.compile(
    r'@require_http_methods\(\["POST"\]\)\ndef save_onboarding\(request\):.*?(?=\n@require_http_methods|\n\ndef |\Z)',
    re.DOTALL
)

new_save = '''@require_http_methods(["POST"])
def save_onboarding(request):
    """Multi-step onboarding: create CustomerAccount, redirect to LOGIN (not auto-login)."""
    from .models import CustomerAccount
    from django.urls import reverse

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

    username = ""
    password = ""
    if not is_logged_in:
        username = request.POST.get("username", "").strip().lower()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        if not username:
            errors.append("Jina la kuingia linahitajika.")
            error_step = 3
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

    # ── DO NOT auto-login. Redirect to login page. ──
    if is_logged_in:
        messages.success(request, "Wasifu wako umeshahifadhiwa. Karibu!")
        return redirect("customer_app:dashboard")

    messages.success(
        request,
        f"Akaunti yako imeundwa! Ingia kwa username «{username}» au simu {phone or ''}.",
    )

    # Build login URL with `next` (respects checkout target)
    login_url = reverse("customer_login")
    if next_url and next_url.startswith("/"):
        return redirect(f"{login_url}?next={next_url}")
    return redirect(f"{login_url}?next=/app/dashboard/")


'''

c = pattern.sub(new_save, c, count=1)
p.write_text(c, encoding="utf-8")
print("[OK] save_onboarding: no auto-login, redirects to login with next")
