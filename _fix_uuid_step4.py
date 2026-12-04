from pathlib import Path

p = Path("core/auth_backends.py")
p.write_text('''from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .models import CustomerAccount


class MultiModelBackend(ModelBackend):
    """Backend: User (staff by email) + CustomerAccount (by username/phone/email)."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None

        # 1. Staff User (by email)
        User = get_user_model()
        try:
            user = User.objects.get(email=username)
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        except User.DoesNotExist:
            pass

        # 2. CustomerAccount (username, phone, or email)
        acc = None
        try:
            acc = CustomerAccount.objects.get(username=username)
        except CustomerAccount.DoesNotExist:
            pass
        if not acc:
            try:
                acc = CustomerAccount.objects.get(phone=username)
            except CustomerAccount.DoesNotExist:
                pass
        if not acc:
            try:
                acc = CustomerAccount.objects.get(email=username)
            except CustomerAccount.DoesNotExist:
                pass

        if acc and acc.check_password(password) and acc.is_active:
            return acc
        return None

    def get_user(self, user_id):
        """Return correct user instance.
        CustomerAccount now uses UUID → no collision with User's integer PK.
        """
        User = get_user_model()

        # Try CustomerAccount first (UUID → will raise ValidationError for int IDs)
        try:
            return CustomerAccount.objects.get(pk=user_id)
        except (CustomerAccount.DoesNotExist, ValueError, ValidationError):
            pass

        # Fallback to staff User (integer PK)
        try:
            return User.objects.get(pk=user_id)
        except (User.DoesNotExist, ValueError, ValidationError):
            return None
''', encoding="utf-8")
print("[OK] auth_backends.py updated (UUID-safe get_user)")
