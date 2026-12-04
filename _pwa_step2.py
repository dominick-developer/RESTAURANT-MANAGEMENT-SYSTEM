from pathlib import Path
import re

p = Path("core/views_customer_auth.py")
c = p.read_text(encoding="utf-8")

# Replace customer_login function
pattern = re.compile(
    r'@require_http_methods\(\["GET", "POST"\]\)\ndef customer_login\(request\):.*?(?=\n@require_http_methods|\n\ndef |\Z)',
    re.DOTALL
)

new_login = '''@require_http_methods(["GET", "POST"])
def customer_login(request):
    from .models import CustomerAccount

    # Already logged in → dashboard
    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        next_url = request.GET.get("next", "/app/dashboard/")
        if not next_url.startswith("/"):
            next_url = "/app/dashboard/"
        return redirect(next_url)

    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()  # username OR phone OR email
        password = request.POST.get("password", "")
        next_url = request.POST.get("next", "") or request.GET.get("next", "")

        acc = authenticate(request, username=phone, password=password)
        if acc is not None and isinstance(acc, CustomerAccount):
            login(request, acc, backend="core.auth_backends.MultiModelBackend")

            # Sync preference
            from .models import CustomerPreference
            if not request.session.session_key:
                request.session.create()
            CustomerPreference.objects.update_or_create(
                session_key=request.session.session_key,
                defaults={
                    "full_name": acc.full_name,
                    "phone": acc.phone or "",
                    "language": acc.language or "sw",
                },
            )

            messages.success(request, f"Karibu tena {acc.full_name}!")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("customer_app:dashboard")
        else:
            messages.error(request, "Jina la kuingia au neno la siri si sahihi.")

    return render(request, "core/customer/login.html")


'''

c = pattern.sub(new_login, c, count=1)
p.write_text(c, encoding="utf-8")
print("[OK] customer_login: redirects to next or dashboard")
