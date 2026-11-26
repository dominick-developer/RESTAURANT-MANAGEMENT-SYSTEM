"""
Real-time API endpoints kwa smartphone KDS, waiter, manager.
Spec §7: Real-time sync, §8: Notifications, §9: Offline handling.
"""
import json
from datetime import datetime
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db import transaction
from django.shortcuts import get_object_or_404

from .models import (
    Order, OrderItem, OrderItemStatus, OrderStatusHistory,
    Device, DeviceActivityLog, RestaurantTable, Notification,
)


def _user_restaurant(user):
    if not hasattr(user, "employee"):
        return None
    return user.employee.restaurant


def _order_to_dict(order):
    """Serialize order to JSON kwa mobile clients."""
    return {
        "id": str(order.id),
        "order_number": order.order_number,
        "status": order.status,
        "status_display": order.get_status_display(),
        "payment_status": order.payment_status,
        "table": order.table.label if order.table else "Takeaway",
        "customer_name": order.customer_name or "",
        "created_at": order.created_at.isoformat(),
        "created_at_short": order.created_at.strftime("%H:%M"),
        "elapsed_minutes": int((timezone.now() - order.created_at).total_seconds() / 60),
        "total_amount": float(order.total_amount),
        "items": [
            {
                "id": str(it.id),
                "name": it.name_snapshot,
                "quantity": it.quantity,
                "notes": it.notes,
                "station": it.item.station.name if it.item.station else "Main",
                "station_id": str(it.item.station.id) if it.item.station else "",
                "line_total": float(it.line_total),
            }
            for it in order.items.select_related("item__station").all()
        ],
    }


# ═══════════════════════════════════════════════════
# KDS POLLING API
# ═══════════════════════════════════════════════════
@login_required
def api_kds_orders(request):
    """
    Return active orders kwa kitchen.
    Query params:
      - station: optional UUID kuchuja order items za station hii
      - statuses: comma-separated list (default: SUBMITTED,ACCEPTED,PREPARING,READY)
    """
    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return JsonResponse({"error": "No restaurant"}, status=403)

    station_id = request.GET.get("station")
    statuses_param = request.GET.get("statuses", "SUBMITTED,ACCEPTED,PREPARING,READY")
    statuses = [s.strip() for s in statuses_param.split(",") if s.strip()]

    qs = Order.objects.filter(
        restaurant=restaurant,
        status__in=statuses,
    ).select_related("table").prefetch_related("items__item__station").order_by("created_at")

    # Filter by station: only show orders that have items in this station
    if station_id:
        qs = qs.filter(items__item__station_id=station_id).distinct()

    orders_data = [_order_to_dict(o) for o in qs]

    return JsonResponse({
        "orders": orders_data,
        "count": len(orders_data),
        "server_time": timezone.now().isoformat(),
    })


# ═══════════════════════════════════════════════════
# ADVANCE ORDER STATUS (Atomically)
# ═══════════════════════════════════════════════════
@login_required
@require_http_methods(["POST"])
def api_order_advance(request, order_id):
    """
    Atomically advance order status. Prevents double-advance from 2 devices.
    """
    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return JsonResponse({"error": "No restaurant"}, status=403)

    try:
        with transaction.atomic():
            order = Order.objects.select_for_update().get(
                id=order_id, restaurant=restaurant,
            )

            NEXT_STATUS = {
                "SUBMITTED": "ACCEPTED",
                "ACCEPTED": "PREPARING",
                "PREPARING": "READY",
                "READY": "SERVED",
                "SERVED": "COMPLETED",
            }

            next_status = NEXT_STATUS.get(order.status)
            if not next_status:
                return JsonResponse({
                    "error": f"Order cannot advance from '{order.status}'",
                    "current_status": order.status,
                }, status=400)

            from_status = order.status
            order.status = next_status
            order.save(update_fields=["status"])

            OrderStatusHistory.objects.create(
                order=order,
                from_status=from_status,
                to_status=next_status,
                changed_by=request.user.full_name,
            )

            # Log activity
            device = Device.objects.filter(restaurant=restaurant, active=True).first()
            if device:
                DeviceActivityLog.objects.create(
                    device=device, action="ORDER_ADVANCE", order=order,
                    metadata=json.dumps({"from": from_status, "to": next_status}),
                )

            # If READY, notify waiters
            if next_status == "READY":
                Notification.objects.create(
                    restaurant=restaurant, role="WAITER",
                    title=f"Oda tayari: {order.order_number}",
                    message=f"{order.table.label if order.table else 'Takeaway'} – Serve",
                    link="/waiter/",
                )
            # If SERVED, notify cashier
            if next_status == "SERVED" and order.payment_status == "PENDING":
                Notification.objects.create(
                    restaurant=restaurant, role="CASHIER",
                    title=f"Malipo yanasubiri: {order.order_number}",
                    message=f"TZS {order.total_amount}",
                    link="/cashier/",
                )

            return JsonResponse({
                "success": True,
                "order_id": str(order.id),
                "from_status": from_status,
                "to_status": next_status,
            })

    except Order.DoesNotExist:
        return JsonResponse({"error": "Order not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# ═══════════════════════════════════════════════════
# HEARTBEAT (Device presence)
# ═══════════════════════════════════════════════════
@login_required
@require_http_methods(["POST"])
def api_heartbeat(request):
    """Update last_active ya device, log kama ni connect ya kwanza."""
    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return JsonResponse({"error": "No restaurant"}, status=403)

    device_id = request.POST.get("device_id") or request.GET.get("device_id")
    if device_id:
        Device.objects.filter(id=device_id, restaurant=restaurant).update(last_active=timezone.now())

    return JsonResponse({"ok": True, "server_time": timezone.now().isoformat()})


# ═══════════════════════════════════════════════════
# WAITER POLLING (Focused on READY orders + table state)
# ═══════════════════════════════════════════════════
@login_required
def api_waiter_orders(request):
    """Return active orders + ready orders kwa waiter."""
    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return JsonResponse({"error": "No restaurant"}, status=403)

    qs = Order.objects.filter(
        restaurant=restaurant,
        status__in=["SUBMITTED", "ACCEPTED", "PREPARING", "READY"],
    ).select_related("table").prefetch_related("items__item__station").order_by("created_at")

    orders_data = [_order_to_dict(o) for o in qs]

    # Table status summary
    tables = [
        {"id": str(t.id), "label": t.label, "status": t.status}
        for t in restaurant.tables.all()
    ]

    return JsonResponse({
        "orders": orders_data,
        "tables": tables,
        "server_time": timezone.now().isoformat(),
    })


# ═══════════════════════════════════════════════════
# MANAGER MONITORING API
# ═══════════════════════════════════════════════════
@login_required
def api_manager_stats(request):
    """Return monitoring stats kwa manager."""
    from django.db.models import Sum, Count

    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return JsonResponse({"error": "No restaurant"}, status=403)

    today = timezone.now().date()

    # Delayed orders: PREPARING for > 20 minutes
    now = timezone.now()
    twenty_mins_ago = now - timezone.timedelta(minutes=20)
    delayed = Order.objects.filter(
        restaurant=restaurant,
        status="PREPARING",
        created_at__lt=twenty_mins_ago,
    ).count()

    return JsonResponse({
        "incoming": Order.objects.filter(restaurant=restaurant, status="SUBMITTED").count(),
        "preparing": Order.objects.filter(restaurant=restaurant, status="PREPARING").count(),
        "ready": Order.objects.filter(restaurant=restaurant, status="READY").count(),
        "delayed": delayed,
        "tables_occupied": restaurant.tables.filter(status="OCCUPIED").count(),
        "tables_total": restaurant.tables.count(),
        "orders_today": Order.objects.filter(restaurant=restaurant, created_at__date=today).count(),
        "revenue_today": float(
            Order.objects.filter(
                restaurant=restaurant, created_at__date=today, payment_status="PAID"
            ).aggregate(s=Sum("total_amount"))["s"] or 0
        ),
        "server_time": now.isoformat(),
    })

# ═══════════════════════════════════════════════════
# PER-ITEM STATUS (Multi-station kitchen – Spec §3)
# ═══════════════════════════════════════════════════
@login_required
@require_http_methods(["POST"])
def api_item_status_update(request, item_id):
    """Update per-item status. Auto-set order to READY when all items ready."""
    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return JsonResponse({"error": "No restaurant"}, status=403)

    new_status = request.POST.get("status", "READY").upper()
    if new_status not in ["PENDING", "PREPARING", "READY"]:
        return JsonResponse({"error": "Invalid status"}, status=400)

    try:
        with transaction.atomic():
            item = OrderItem.objects.select_related("order").get(
                id=item_id, order__restaurant=restaurant,
            )
            status_obj, _ = OrderItemStatus.objects.get_or_create(
                order_item=item, defaults={"status": "PENDING"},
            )
            status_obj.status = new_status
            status_obj.updated_by = request.user.full_name
            status_obj.save()

            # Check kama items zote za order hii ni READY
            all_ready = not item.order.items.exclude(
                station_status__status="READY"
            ).exists()

            order_status_changed = False
            if all_ready and item.order.status in ["SUBMITTED", "ACCEPTED", "PREPARING"]:
                old = item.order.status
                item.order.status = "READY"
                item.order.save(update_fields=["status"])
                OrderStatusHistory.objects.create(
                    order=item.order, from_status=old, to_status="READY",
                    changed_by=f"Auto (all items ready)",
                )
                order_status_changed = True

                Notification.objects.create(
                    restaurant=restaurant, role="WAITER",
                    title=f"Oda tayari: {item.order.order_number}",
                    message=f"{item.order.table.label if item.order.table else 'Takeaway'} – Serve",
                    link="/waiter/",
                )

            return JsonResponse({
                "success": True,
                "item_id": str(item.id),
                "status": new_status,
                "all_ready": all_ready,
                "order_status_changed": order_status_changed,
                "new_order_status": item.order.status,
            })

    except OrderItem.DoesNotExist:
        return JsonResponse({"error": "Item not found"}, status=404)


# ═══════════════════════════════════════════════════
# CALL WAITER – customer anaomba mhudumu
# ═══════════════════════════════════════════════════
@csrf_exempt
@require_http_methods(["POST"])
def api_call_waiter(request, token):
    """Customer anaomba mhudumu. Public endpoint – no auth needed."""
    from .models import TableQrToken
    qr = TableQrToken.objects.select_related("table__restaurant").filter(
        token=token, active=True,
    ).first()
    if not qr:
        return JsonResponse({"error": "Invalid table"}, status=404)

    table = qr.table
    Notification.objects.create(
        restaurant=table.restaurant, role="WAITER",
        title=f"🔔 Mteja anaita – {table.label}",
        message=f"Meza {table.label} inahitaji mhudumu",
        link="/waiter/",
    )

    return JsonResponse({
        "success": True,
        "message": f"Mhudumu ameitwa kwenye {table.label}",
    })


# ═══════════════════════════════════════════════════
# WAITER: RESOLVE CALL (mark alert as handled)
# ═══════════════════════════════════════════════════
@login_required
@require_http_methods(["POST"])
def api_resolve_call(request, notif_id):
    """Waiter anathibitisha ka respond kwa mteja."""
    restaurant = _user_restaurant(request.user)
    notif = get_object_or_404(Notification, id=notif_id, restaurant=restaurant)
    notif.is_read = True
    notif.save(update_fields=["is_read"])
    return JsonResponse({"success": True})


# ═══════════════════════════════════════════════════
# MANAGER: DELAYED ORDERS DETAIL
# ═══════════════════════════════════════════════════
@login_required
def api_manager_delayed(request):
    """Return delayed orders (> 20 min PREPARING) kwa manager."""
    restaurant = _user_restaurant(request.user)
    if not restaurant:
        return JsonResponse({"error": "No restaurant"}, status=403)

    twenty_mins_ago = timezone.now() - timezone.timedelta(minutes=20)
    delayed = Order.objects.filter(
        restaurant=restaurant,
        status__in=["SUBMITTED", "ACCEPTED", "PREPARING"],
        created_at__lt=twenty_mins_ago,
    ).select_related("table").order_by("created_at")

    data = []
    for o in delayed:
        elapsed = int((timezone.now() - o.created_at).total_seconds() / 60)
        data.append({
            "id": str(o.id),
            "order_number": o.order_number,
            "table": o.table.label if o.table else "Takeaway",
            "status": o.get_status_display(),
            "elapsed_minutes": elapsed,
            "items_count": o.items.count(),
        })

    return JsonResponse({"delayed": data, "count": len(data)})
