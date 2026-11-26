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