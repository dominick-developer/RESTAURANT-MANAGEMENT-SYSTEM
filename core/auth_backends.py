from django.contrib.auth.backends import ModelBackend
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

from django.contrib import auth
from django.contrib.auth.models import AnonymousUser
from django.utils.functional import SimpleLazyObject


def get_multi_user(request):
    if not hasattr(request, "_cached_user"):
        session_key = request.session.get(auth.SESSION_KEY)
        if not session_key:
            request._cached_user = AnonymousUser()
        else:
            try:
                request._cached_user = CustomerAccount.objects.get(pk=session_key)
            except (CustomerAccount.DoesNotExist, ValueError, ValidationError):
                try:
                    request._cached_user = auth.get_user(request)
                except (ValueError, ValidationError):
                    request._cached_user = AnonymousUser()
    return request._cached_user


class MultiModelAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.user = SimpleLazyObject(lambda: get_multi_user(request))
        return self.get_response(request)
