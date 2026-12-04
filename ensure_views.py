from pathlib import Path
Path("core/views_customer_auth.py").write_text('''"""Customer authentication views."""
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
            messages.success(request, f"Karibu {acc.full_name}!")
            return redirect("customer_profile")

    return render(request, "core/customer/register.html")


@require_http_methods(["GET", "POST"])
def customer_login(request):
    if request.user.is_authenticated and isinstance(request.user, CustomerAccount):
        return redirect("customer_profile")

    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        password = request.POST.get("password", "")
        acc = authenticate(request, username=phone, password=password)
        if acc is not None and isinstance(acc, CustomerAccount):
            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            messages.success(request, f"Karibu tena {acc.full_name}!")
            return redirect("customer_profile")
        else:
            messages.error(request, "Namba au password si sahihi.")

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
''', encoding="utf-8")
print("[OK] core/views_customer_auth.py")
