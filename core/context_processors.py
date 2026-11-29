from django.db.models import Q


def notifications(request):
    if not request.user.is_authenticated:
        return {"unread_notifications": 0}
    try:
        employee = request.user.employee
    except Exception:
        return {"unread_notifications": 0}

    from core.models import Notification
    count = Notification.objects.filter(
        Q(restaurant=employee.restaurant),
        Q(role="") | Q(role=employee.role) | Q(recipient=request.user),
        is_read=False,
    ).count()
    return {"unread_notifications": count}

def user_role(request):
    """Inarudisha role ya mtumiaji (OWNER, MANAGER, WAITER...) na flags."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {"user_role": None, "is_platform_admin": False, "employee": None}

    role = None
    employee = None
    try:
        employee = user.employee
        role = employee.role
    except Exception:
        pass

    return {
        "user_role": role,
        "is_platform_admin": getattr(user, "is_platform_admin", False),
        "employee": employee,
    }
