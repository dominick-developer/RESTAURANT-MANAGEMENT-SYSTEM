from pathlib import Path

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# ─── Update save_onboarding: sync to CustomerAccount kama logged-in ───
old_save = '''@require_http_methods(["POST"])
def save_onboarding(request):
    sk = _get_or_create_session(request)
    CustomerPreference.objects.update_or_create(
        session_key=sk,
        defaults={
            "full_name": request.POST.get("full_name", "").strip(),
            "phone": request.POST.get("phone", "").strip(),
            "preferred_meal_type": request.POST.get("preferred_meal_type", "LUNCH"),
            "preferred_eat_time": request.POST.get("preferred_eat_time") or None,
            "language": request.POST.get("language", "sw"),
        },
    )
    messages.success(request, "Karibu! Tumeandaa kila kitu kwa ajili yako.")
    return redirect("customer_app:dashboard")'''

new_save = '''@require_http_methods(["POST"])
def save_onboarding(request):
    from .models import CustomerAccount

    full_name = request.POST.get("full_name", "").strip()
    phone = request.POST.get("phone", "").strip()
    meal_type = request.POST.get("preferred_meal_type", "LUNCH")
    eat_time = request.POST.get("preferred_eat_time") or None
    language = request.POST.get("language", "sw")

    # 1. Save to session preference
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

    # 2. Kama logged-in customer, sync to account pia
    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        request.user.full_name = full_name or request.user.full_name
        if phone:
            request.user.phone = phone
        request.user.language = language
        request.user.save()

    messages.success(request, "Karibu! Tumeandaa kila kitu kwa ajili yako.")
    return redirect("customer_app:dashboard")'''

if old_save in c:
    c = c.replace(old_save, new_save, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] save_onboarding syncs to CustomerAccount if logged in")
else:
    print("[WARN] save_onboarding pattern not matched")
