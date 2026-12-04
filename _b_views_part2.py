from pathlib import Path

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

if "def order_now_start(" in c:
    print("[SKIP] Order Now views tayari zipo")
    raise SystemExit(0)

new_views = '''

# ═══════════════════════════════════════════════════════════════
# ORDER NOW — Queue vs Delivery flow
# ═══════════════════════════════════════════════════════════════

def order_now_start(request):
    """Ukurasa wa kuchagua: Wahi Foleni au Delivery."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")
    return render(request, "core/customer_app/order_now_choice.html", {"preference": pref})


def queue_pick_restaurant(request):
    """Orodha ya migahawa ya kuchagua kwa GPS filter."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurants = list(Restaurant.objects.filter(status="ACTIVE").select_related("settings").order_by("name")[:30])
    restaurants_geo = []
    for r in restaurants:
        s = getattr(r, "settings", None)
        restaurants_geo.append({
            "id": str(r.id), "name": r.name,
            "lat": float(r.latitude) if r.latitude else None,
            "lng": float(r.longitude) if r.longitude else None,
        })

    return render(request, "core/customer_app/queue_pick_restaurant.html", {
        "preference": pref,
        "restaurants": restaurants,
        "restaurants_geo": restaurants_geo,
    })


@require_http_methods(["POST"])
def queue_join(request, restaurant_id):
    """Mteja anajiunga foleni — hold 15 min + points."""
    from .models import QueueTicket, LoyaltyAccount, LoyaltyTransaction

    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurant = get_object_or_404(Restaurant, id=restaurant_id, status="ACTIVE")

    # Cancel old tickets kwa session hii
    if request.session.session_key:
        QueueTicket.objects.filter(
            customer_session=request.session.session_key, status="HOLDING"
        ).update(status="CANCELLED")

    phone = (request.POST.get("phone") or pref.phone or "").strip()
    if not phone:
        messages.error(request, "Tafadhali weka namba yako ya simu.")
        return redirect("customer_app:queue_pick")

    # Award points
    settings_obj = getattr(restaurant, "settings", None)
    points_awarded = 0
    if pref.phone and settings_obj and settings_obj.points_per_queue_join > 0:
        account, _ = LoyaltyAccount.objects.get_or_create(
            restaurant=restaurant, phone_number=pref.phone,
            defaults={"points_balance": 0},
        )
        account.points_balance += settings_obj.points_per_queue_join
        account.save(update_fields=["points_balance"])
        LoyaltyTransaction.objects.create(
            account=account, points=settings_obj.points_per_queue_join,
            transaction_type="EARN",
            description=f"Foleni {restaurant.name}",
        )
        points_awarded = settings_obj.points_per_queue_join

    ticket = QueueTicket.objects.create(
        restaurant=restaurant,
        phone=phone,
        customer_name=pref.full_name,
        status="HOLDING",
        expires_at=timezone.now() + timedelta(minutes=15),
        customer_session=request.session.session_key or "",
        points_awarded=points_awarded,
    )
    return redirect("customer_app:queue_status", ticket_id=ticket.id)


def queue_status(request, ticket_id):
    """Ukurasa wa countdown — dakika 15."""
    from .models import QueueTicket
    ticket = get_object_or_404(QueueTicket, id=ticket_id)

    # Check expiry on access
    if ticket.status == "HOLDING" and ticket.expires_at < timezone.now():
        ticket.status = "EXPIRED"
        ticket.save(update_fields=["status"])

    pref = _get_preference(request)
    return render(request, "core/customer_app/queue_hold.html", {
        "ticket": ticket, "preference": pref,
        "seconds_remaining": ticket.seconds_remaining,
    })


@require_http_methods(["POST"])
def queue_cancel(request, ticket_id):
    from .models import QueueTicket
    ticket = get_object_or_404(QueueTicket, id=ticket_id)
    if ticket.status == "HOLDING":
        ticket.status = "CANCELLED"
        ticket.save(update_fields=["status"])
        messages.info(request, "Nafasi yako imeachwa.")
    return redirect("customer_app:dashboard")


# ═══════════════════════════════════════════════════════════════
# DELIVERY
# ═══════════════════════════════════════════════════════════════

def delivery_setup(request):
    """Form ya delivery — chagua mgahawa + eneo + GPS."""
    from .models import ServiceArea

    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurants = list(Restaurant.objects.filter(status="ACTIVE").select_related("settings").order_by("name")[:30])
    restaurants_geo = []
    for r in restaurants:
        s = getattr(r, "settings", None)
        restaurants_geo.append({
            "id": str(r.id), "name": r.name,
            "lat": float(r.latitude) if r.latitude else None,
            "lng": float(r.longitude) if r.longitude else None,
            "delivery_enabled": bool(s and s.delivery_enabled),
            "radius_km": float(s.delivery_radius_km) if s else 0,
            "delivery_fee": float(s.delivery_fee) if s else 0,
        })

    areas = list(ServiceArea.objects.filter(active=True).order_by("name"))
    areas_geo = [{
        "id": str(a.id), "name": a.name,
        "lat": float(a.latitude), "lng": float(a.longitude),
        "radius_km": float(a.radius_km),
    } for a in areas]

    return render(request, "core/customer_app/delivery_setup.html", {
        "preference": pref,
        "restaurants": restaurants,
        "restaurants_geo": restaurants_geo,
        "areas": areas,
        "areas_geo": areas_geo,
    })


@require_http_methods(["POST"])
def delivery_confirm(request):
    """Inaunda DeliveryRequest — inathibitisha GPS ni ndani ya eneo."""
    from .models import DeliveryRequest, ServiceArea, LoyaltyAccount, LoyaltyTransaction

    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    try:
        restaurant_id = request.POST.get("restaurant_id")
        restaurant = Restaurant.objects.get(id=restaurant_id, status="ACTIVE")
    except Exception:
        messages.error(request, "Mgahawa si sahihi.")
        return redirect("customer_app:delivery_setup")

    phone = (request.POST.get("phone") or "").strip()
    address = (request.POST.get("address") or "").strip()
    lat_raw = request.POST.get("lat")
    lng_raw = request.POST.get("lng")

    if not (phone and address and lat_raw and lng_raw):
        messages.error(request, "Jaza sehemu zote (simu, anwani, na ruhusu GPS).")
        return redirect("customer_app:delivery_setup")

    try:
        lat = float(lat_raw)
        lng = float(lng_raw)
    except Exception:
        messages.error(request, "GPS si sahihi.")
        return redirect("customer_app:delivery_setup")

    # Validate — location iko ndani ya ServiceArea yoyote?
    matched_area = None
    for area in ServiceArea.objects.filter(active=True):
        d = _haversine_km(lat, lng, float(area.latitude), float(area.longitude))
        if d <= float(area.radius_km):
            matched_area = area
            break

    if not matched_area:
        messages.error(request, "Eneo lako halijulikani. Chagua eneo maarufu (Mikocheni, Masaki, Kariakoo...).")
        return redirect("customer_app:delivery_setup")

    # Award points
    settings_obj = getattr(restaurant, "settings", None)
    points_awarded = 0
    if pref.phone and settings_obj and settings_obj.points_per_delivery > 0:
        account, _ = LoyaltyAccount.objects.get_or_create(
            restaurant=restaurant, phone_number=pref.phone,
            defaults={"points_balance": 0},
        )
        account.points_balance += settings_obj.points_per_delivery
        account.save(update_fields=["points_balance"])
        LoyaltyTransaction.objects.create(
            account=account, points=settings_obj.points_per_delivery,
            transaction_type="EARN",
            description=f"Delivery {restaurant.name}",
        )
        points_awarded = settings_obj.points_per_delivery

    dr = DeliveryRequest.objects.create(
        restaurant=restaurant, phone=phone, customer_name=pref.full_name,
        address_text=address, latitude=lat, longitude=lng,
        service_area=matched_area, status="PENDING",
        expires_at=timezone.now() + timedelta(minutes=15),
        customer_session=request.session.session_key or "",
        points_awarded=points_awarded,
    )

    # Store delivery mode kwenye session ya restaurant
    request.session[f"delivery_id_{restaurant.id}"] = str(dr.id)
    messages.success(
        request,
        f"✅ Delivery imeandaliwa kwa {matched_area.name}! +{points_awarded} points 🎁"
    )
    return redirect("customer_app:preorder_menu", restaurant_id=restaurant.id)


# ═══════════════════════════════════════════════════════════════
# REWARDS + EXPLORE
# ═══════════════════════════════════════════════════════════════

def rewards(request):
    """Ukurasa kamili wa rewards — points, history, redemption."""
    from .models import LoyaltyAccount, LoyaltyTransaction, RestaurantSettings

    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    accounts = []
    total_points = 0
    transactions = []
    min_pts = 1000
    reward_val = 5000

    if pref.phone:
        accounts = list(LoyaltyAccount.objects.filter(phone_number=pref.phone).select_related("restaurant"))
        total_points = sum(a.points_balance for a in accounts)
        for a in accounts:
            transactions.extend(LoyaltyTransaction.objects.filter(account=a).order_by("-created_at")[:10])
        transactions = sorted(transactions, key=lambda t: t.created_at, reverse=True)[:20]

        if accounts:
            first_s = getattr(accounts[0].restaurant, "settings", None)
            if first_s:
                min_pts = first_s.loyalty_min_points_for_reward
                reward_val = first_s.loyalty_reward_value_tzs

    return render(request, "core/customer_app/rewards.html", {
        "preference": pref,
        "accounts": accounts,
        "total_points": total_points,
        "transactions": transactions,
        "min_pts": min_pts,
        "reward_val": reward_val,
        "can_redeem": total_points >= min_pts,
    })


def explore(request):
    """Gundua — orodha ya migahawa + button ya Scan QR."""
    pref = _get_preference(request)
    if not pref or not pref.full_name:
        return redirect("customer_app:app_home")

    restaurants = list(Restaurant.objects.filter(status="ACTIVE").select_related("settings").order_by("name")[:30])
    restaurants_geo = []
    for r in restaurants:
        s = getattr(r, "settings", None)
        restaurants_geo.append({
            "id": str(r.id), "name": r.name,
            "lat": float(r.latitude) if r.latitude else None,
            "lng": float(r.longitude) if r.longitude else None,
            "delivery_enabled": bool(s and s.delivery_enabled),
            "radius_km": float(s.delivery_radius_km) if s else 0,
            "delivery_fee": float(s.delivery_fee) if s else 0,
        })

    return render(request, "core/customer_app/explore.html", {
        "preference": pref,
        "restaurants": restaurants,
        "restaurants_geo": restaurants_geo,
    })
'''

c = c.rstrip() + new_views
p.write_text(c, encoding="utf-8")
print("[OK] Views 8 zimeongezwa (order_now, queue_pick, queue_join, queue_status, queue_cancel, delivery_setup, delivery_confirm, rewards_real, explore_real)")
