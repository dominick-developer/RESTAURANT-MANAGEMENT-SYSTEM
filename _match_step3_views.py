from pathlib import Path

Path("core/views_match_day.py").write_text('''"""Match Day Mode: matches, reservations, match-day menu, countdown."""
from datetime import datetime, timedelta
from decimal import Decimal

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.db import transaction

from .models import (
    MatchEvent, TableReservation, MatchDayMenu,
    Restaurant, RestaurantTable, Order, OrderItem, CustomerPreference,
)


# ═══════════════════════════════════════════════════════════════
# PUBLIC: MATCHES LIST
# ═══════════════════════════════════════════════════════════════

def matches_list(request):
    """Public: orodha ya mechi zinazokuja (across restaurants)."""
    from django.db.models import Q

    now = timezone.now()

    # Mechi zinazokuja (next 30 days)
    upcoming = MatchEvent.objects.filter(
        is_published=True,
        match_datetime__gte=now - timedelta(hours=2),
        match_datetime__lte=now + timedelta(days=30),
    ).select_related("restaurant").order_by("match_datetime")

    # Live matches
    live = [m for m in upcoming if m.is_live]

    # Filter kwa restaurant
    restaurant_filter = request.GET.get("restaurant", "").strip()
    if restaurant_filter:
        upcoming = upcoming.filter(restaurant__id=restaurant_filter)

    return render(request, "core/match_day/matches_list.html", {
        "upcoming": upcoming,
        "live": live,
        "restaurant_filter": restaurant_filter,
        "now": now,
    })


# ═══════════════════════════════════════════════════════════════
# PUBLIC: MATCH DETAIL
# ═══════════════════════════════════════════════════════════════

def match_detail(request, match_id):
    """Public: maelezo ya mechi + reservations + special menu."""
    match = get_object_or_404(MatchEvent, id=match_id, is_published=True)

    # Tables available kwa reservation
    tables = match.restaurant.tables.filter(status="AVAILABLE").order_by("label")

    # Reservations zilizopo kwa mechi hii
    reservations = match.reservations.filter(
        status__in=["PENDING", "CONFIRMED"],
    ).select_related("table")

    # Countdown
    now = timezone.now()
    time_until = match.match_datetime - now

    # Special menu
    special_menu = match.special_menu_items.filter(available=True).order_by("sort_order", "name")

    return render(request, "core/match_day/match_detail.html", {
        "match": match,
        "tables": tables,
        "reservations": reservations,
        "time_until": time_until,
        "special_menu": special_menu,
    })


# ═══════════════════════════════════════════════════════════════
# PUBLIC: MAKE RESERVATION
# ═══════════════════════════════════════════════════════════════

@require_http_methods(["GET", "POST"])
def make_reservation(request, match_id):
    """Reserve meza kwa mechi."""
    match = get_object_or_404(MatchEvent, id=match_id, is_published=True)

    # Check kama mechi imeanza
    if match.match_datetime <= timezone.now():
        messages.error(request, "Mechi hii imeshaanza. Huwezi kufanya reservation.")
        return redirect("match_detail", match_id=match.id)

    if request.method == "POST":
        customer_name = request.POST.get("customer_name", "").strip()
        customer_phone = request.POST.get("customer_phone", "").strip()
        customer_email = request.POST.get("customer_email", "").strip()
        party_size = int(request.POST.get("party_size", 2))
        table_id = request.POST.get("table_id", "").strip()
        reservation_date = request.POST.get("reservation_date", "").strip()
        reservation_time = request.POST.get("reservation_time", "").strip()
        notes = request.POST.get("notes", "").strip()

        errors = []

        if not customer_name:
            errors.append("Jina linahitajika.")
        if not customer_phone:
            errors.append("Namba ya simu inahitajika.")
        if party_size < 1:
            errors.append("Idadi ya watu lazima iwe angalau 1.")
        if not table_id:
            errors.append("Tafadhali chagua meza.")
        if not reservation_date or not reservation_time:
            errors.append("Tarehe na muda vinahitajika.")

        # Validate table
        table = None
        if table_id:
            table = RestaurantTable.objects.filter(id=table_id, restaurant=match.restaurant).first()
            if not table:
                errors.append("Meza haipo.")
            elif table.capacity < party_size:
                errors.append(f"Meza hii inatosha watu {table.capacity} tu (umeomba {party_size}).")

        # Check kama meza tayari imereserved kwa muda huo
        if table and reservation_date and reservation_time:
            existing = TableReservation.objects.filter(
                match_event=match,
                table=table,
                reservation_date=reservation_date,
                reservation_time=reservation_time,
                status__in=["PENDING", "CONFIRMED"],
            ).exists()
            if existing:
                errors.append("Meza hii tayari imereserved kwa muda huu. Tafadhali chagua meza nyingine.")

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, "core/match_day/make_reservation.html", {
                "match": match,
                "tables": match.restaurant.tables.filter(status="AVAILABLE").order_by("label"),
                "form_data": request.POST,
            })

        # Create reservation
        try:
            with transaction.atomic():
                reservation = TableReservation.objects.create(
                    restaurant=match.restaurant,
                    match_event=match,
                    table=table,
                    customer_name=customer_name,
                    customer_phone=customer_phone,
                    customer_email=customer_email,
                    party_size=party_size,
                    reservation_date=reservation_date,
                    reservation_time=reservation_time,
                    notes=notes,
                    status="PENDING",
                )

            messages.success(
                request,
                f"Reservation imepokelewa! Tutakupigia simu {customer_phone} kuthibitisha.",
            )
            return redirect("reservation_success", reservation_id=reservation.id)

        except Exception as e:
            messages.error(request, f"Hitilafu: {str(e)}")
            return render(request, "core/match_day/make_reservation.html", {
                "match": match,
                "tables": match.restaurant.tables.filter(status="AVAILABLE").order_by("label"),
                "form_data": request.POST,
            })

    # GET
    return render(request, "core/match_day/make_reservation.html", {
        "match": match,
        "tables": match.restaurant.tables.filter(status="AVAILABLE").order_by("label"),
    })


def reservation_success(request, reservation_id):
    """Ukurasa wa mafanikio baada ya reservation."""
    reservation = get_object_or_404(TableReservation, id=reservation_id)
    return render(request, "core/match_day/reservation_success.html", {
        "reservation": reservation,
        "match": reservation.match_event,
    })


# ═══════════════════════════════════════════════════════════════
# API: COUNTDOWN (for live updates)
# ═══════════════════════════════════════════════════════════════

def match_countdown_api(request, match_id):
    """JSON: muda uliobaki kwa mechi."""
    match = get_object_or_404(MatchEvent, id=match_id)

    now = timezone.now()
    delta = match.match_datetime - now

    if delta.total_seconds() > 0:
        # Upcoming
        return JsonResponse({
            "status": "UPCOMING",
            "days": delta.days,
            "hours": delta.seconds // 3600,
            "minutes": (delta.seconds % 3600) // 60,
            "seconds": delta.seconds % 60,
            "total_seconds": int(delta.total_seconds()),
        })
    elif match.is_live:
        # Live
        end_delta = (match.kickoff_end or (match.match_datetime + timedelta(hours=2))) - now
        return JsonResponse({
            "status": "LIVE",
            "minutes_played": int((now - match.match_datetime).total_seconds() / 60),
            "minutes_remaining": max(0, int(end_delta.total_seconds() / 60)),
        })
    else:
        # Ended
        return JsonResponse({"status": "ENDED"})


# ═══════════════════════════════════════════════════════════════
# OWNER: MANAGE MATCHES & RESERVATIONS
# ═══════════════════════════════════════════════════════════════

@login_required
def owner_matches(request):
    """Owner/manager: simamia mechi za mgahawa wake."""
    try:
        employee = request.user.employee
        if employee.role not in ("OWNER", "MANAGER"):
            return HttpResponseForbidden("Ruhusa haitoshi.")
        restaurant = employee.restaurant
    except Exception:
        return HttpResponseForbidden("Ruhusa haitoshi.")

    matches = MatchEvent.objects.filter(restaurant=restaurant).order_by("-match_datetime")

    return render(request, "core/match_day/owner_matches.html", {
        "restaurant": restaurant,
        "matches": matches,
    })


@login_required
def owner_reservations(request, match_id):
    """Owner/manager: simamia reservations za mechi."""
    try:
        employee = request.user.employee
        if employee.role not in ("OWNER", "MANAGER"):
            return HttpResponseForbidden("Ruhusa haitoshi.")
        restaurant = employee.restaurant
    except Exception:
        return HttpResponseForbidden("Ruhusa haitoshi.")

    match = get_object_or_404(MatchEvent, id=match_id, restaurant=restaurant)

    if request.method == "POST":
        reservation_id = request.POST.get("reservation_id")
        action = request.POST.get("action")
        reservation = get_object_or_404(TableReservation, id=reservation_id, match_event=match)

        if action == "confirm":
            reservation.status = "CONFIRMED"
            reservation.confirmed_by = request.user.full_name
            reservation.confirmed_at = timezone.now()
            reservation.save()
            messages.success(request, f"Reservation ya {reservation.customer_name} imethibitishwa.")
        elif action == "cancel":
            reservation.status = "CANCELLED"
            reservation.cancelled_reason = request.POST.get("reason", "")
            reservation.save()
            messages.warning(request, f"Reservation ya {reservation.customer_name} imefutwa.")

        return redirect("owner_reservations", match_id=match.id)

    reservations = match.reservations.all().select_related("table").order_by("-created_at")

    return render(request, "core/match_day/owner_reservations.html", {
        "restaurant": restaurant,
        "match": match,
        "reservations": reservations,
    })
''', encoding="utf-8")
print("[OK] core/views_match_day.py created")
