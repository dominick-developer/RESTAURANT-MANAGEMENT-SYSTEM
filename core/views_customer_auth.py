"""Customer authentication views."""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from .models import CustomerAccount


@require_http_methods(["GET", "POST"])
def customer_register(request):
    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        return redirect("customer_profile")

    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        password = request.POST.get("password", "")
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()

        if not phone or not password or not full_name:
            messages.error(request, "Jaza namba, jina, na password.")
        elif len(password) < 8:
            messages.error(request, "Password iwe angalau herufi 8.")
        elif CustomerAccount.objects.filter(phone=phone).exists():
            messages.error(request, "Namba hii imesajiliwa.")
        else:
            acc = CustomerAccount.objects.create_customer(
                phone=phone, password=password, full_name=full_name, email=email,
            )
            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            request.session["_auth_user_type"] = "customer"
            messages.success(request, f"Karibu {acc.full_name}!")
            return redirect("customer_profile")

    return render(request, "core/customer/register.html")


@require_http_methods(["GET", "POST"])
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



@require_http_methods(["GET", "POST"])
def customer_logout(request):
    logout(request)
    messages.success(request, "Umetoka.")
    return redirect("customer_login")


@login_required
def customer_profile(request):
    if not isinstance(request.user, CustomerAccount):
        return redirect("login")

    if request.method == "POST":
        request.user.full_name = request.POST.get("full_name", request.user.full_name)
        request.user.email = request.POST.get("email", request.user.email)
        request.user.save()
        messages.success(request, "Wasifu umehifadhiwa.")
        return redirect("customer_profile")

    return render(request, "core/customer/profile.html")
