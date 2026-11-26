from .models import AuditLog


def log_action(user, restaurant, action, entity_type, entity_id="", details="", request=None):
    ip = None
    if request:
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        if xff:
            ip = xff.split(",")[0].strip()
        else:
            ip = request.META.get("REMOTE_ADDR")
    AuditLog.objects.create(
        restaurant=restaurant,
        user=user if getattr(user, "is_authenticated", False) else None,
        user_label=getattr(user, "full_name", "System") if getattr(user, "is_authenticated", False) else "System",
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
        details=details,
        ip_address=ip,
    )