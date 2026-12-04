from pathlib import Path

# auth_backends.py
Path("core/auth_backends.py").write_text('''from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from .models import CustomerAccount


class MultiModelBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        User = get_user_model()
        try:
            user = User.objects.get(email=username)
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        except User.DoesNotExist:
            pass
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

# customer_urls.py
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
