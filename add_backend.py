from pathlib import Path
p = Path("core/auth_backends.py")
content = '''from django.contrib.auth.backends import ModelBackend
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
'''
p.write_text(content, encoding="utf-8")
print(f"[OK] {p} created")
