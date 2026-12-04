from pathlib import Path

Path("core/views_signup.py").write_text('''"""Signup flow: choice → customer/owner/employee."""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.views.decorators.http import require_http_methods
from .models import CustomerAccount, Restaurant


def signup_choice(request):
    """Ukurasa wa kuchagua aina ya mtumiaji."""
    return render(request, "core/signup/choice.html")


@require_http_methods(["GET", "POST"])
def signup_customer(request):
    """Registration ya mteja: username + password (contact optional)."""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")
        full_name = request.POST.get("full_name", "").strip()
        contact = request.POST.get("contact", "").strip()

        errors = []
        if not username:
            errors.append("Jina la mtumiaji linahitajika.")
        elif len(username) < 3:
            errors.append("Jina la mtumiaji liwe angalau herufi 3.")
        elif not username.replace("_", "").replace(".", "").isalnum():
            errors.append("Jina la mtumiaji litumie herufi, namba, dot au underscore tu.")
        elif CustomerAccount.objects.filter(username=username).exists():
            errors.append("Jina la mtumiaji tayari linatumika.")

        if not password:
            errors.append("Neno la siri linahitajika.")
        elif len(password) < 8:
            errors.append("Neno la siri liwe angalau herufi 8.")
        elif password != password2:
            errors.append("Maneno ya siri hayafanani.")

        if not full_name:
            errors.append("Jina kamili linahitajika.")

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, "core/signup/customer.html", {"form_data": request.POST})

        # Determine contact type
        phone = ""
        email = ""
        if contact:
            if "@" in contact:
                email = contact
            else:
                phone = contact
            # Check uniqueness
            if phone and CustomerAccount.objects.filter(phone=phone).exists():
                messages.error(request, "Namba ya simu tayari inatumika.")
                return render(request, "core/signup/customer.html", {"form_data": request.POST})

        try:
            acc = CustomerAccount.objects.create(
                username=username,
                full_name=full_name,
                phone=phone or None,
                email=email,
                is_active=True,
            )
            acc.set_password(password)
            acc.save()

            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            messages.success(request, f"Karibu {acc.full_name}! Akaunti yako imeundwa.")
            return redirect("customer_app:dashboard")
        except Exception as e:
            messages.error(request, f"Hitilafu imetokea: {str(e)}")
            return render(request, "core/signup/customer.html", {"form_data": request.POST})

    return render(request, "core/signup/customer.html")


def signup_owner(request):
    """Info page kwa mwanzilishi — contact + preview."""
    restaurants = Restaurant.objects.filter(status="ACTIVE").order_by("name")[:6]
    return render(request, "core/signup/owner.html", {"restaurants": restaurants})


def signup_employee(request):
    """Info page kwa mfanyakazi."""
    return render(request, "core/signup/employee.html")
''', encoding="utf-8")
print("[OK] core/views_signup.py")
