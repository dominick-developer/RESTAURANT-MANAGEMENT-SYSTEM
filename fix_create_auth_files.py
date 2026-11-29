from pathlib import Path

# ─── 1. core/auth_backends.py ───
Path("core/auth_backends.py").write_text('''from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from .models import CustomerAccount


class MultiModelBackend(ModelBackend):
    """Backend inayoruhusu User (staff) na CustomerAccount (mteja) ku-login kwa pamoja."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None

        # Jaribu staff User kwanza
        User = get_user_model()
        try:
            user = User.objects.get(email=username)
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        except User.DoesNotExist:
            pass

        # Jaribu CustomerAccount
        try:
            acc = CustomerAccount.objects.get(phone=username)
            if acc.check_password(password) and acc.is_active:
                return acc
        except CustomerAccount.DoesNotExist:
            pass

        return None

    def get_user(self, user_id):
        User = get_user_model()
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            pass
        try:
            return CustomerAccount.objects.get(pk=user_id)
        except CustomerAccount.DoesNotExist:
            return None
''', encoding="utf-8")
print("[OK] core/auth_backends.py")

# ─── 2. core/views_customer_auth.py ───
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
        return redirect("customer_dashboard")

    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        password = request.POST.get("password", "")
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        language = request.POST.get("language", "sw")

        if not phone or not password or not full_name:
            messages.error(request, "Tafadhali jaza namba ya simu, jina, na password.")
        elif len(password) < 8:
            messages.error(request, "Password iwe angalau herufi 8.")
        elif CustomerAccount.objects.filter(phone=phone).exists():
            messages.error(request, "Namba hii imesajiliwa. Jaribu kuingia.")
        else:
            acc = CustomerAccount.objects.create_customer(
                phone=phone, password=password, full_name=full_name,
                email=email, language=language,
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
    messages.success(request, "Umetoka kwa mafanikio.")
    return redirect("customer_login")


@login_required
def customer_profile(request):
    if not isinstance(request.user, CustomerAccount):
        return redirect("login")

    if request.method == "POST":
        request.user.full_name = request.POST.get("full_name", request.user.full_name)
        request.user.email = request.POST.get("email", request.user.email)
        request.user.language = request.POST.get("language", request.user.language)
        request.user.notif_transactional = "notif_transactional" in request.POST
        request.user.notif_marketing = "notif_marketing" in request.POST
        birthday = request.POST.get("birthday", "").strip()
        if birthday:
            request.user.birthday = birthday
        request.user.save()
        messages.success(request, "Wasifu wako umehifadhiwa.")
        return redirect("customer_profile")

    return render(request, "core/customer/profile.html")
''', encoding="utf-8")
print("[OK] core/views_customer_auth.py")

# ─── 3. core/customer_urls.py ───
Path("core/customer_urls.py").write_text('''from django.urls import path
from . import views_customer_auth as auth

urlpatterns = [
    path("register/", auth.customer_register, name="customer_register"),
    path("login/", auth.customer_login, name="customer_login"),
    path("logout/", auth.customer_logout, name="customer_logout"),
    path("profile/", auth.customer_profile, name="customer_profile"),
]
''', encoding="utf-8")
print("[OK] core/customer_urls.py")
