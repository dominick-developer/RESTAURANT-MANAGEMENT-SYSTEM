from pathlib import Path

p = Path("core/views_restaurant_admin.py")
if p.exists():
    print("[SKIP] core/views_restaurant_admin.py tayari ipo — merge manually")
else:
    content = """from decimal import Decimal, InvalidOperation
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from core.models import Restaurant, RestaurantSettings


def user_can_manage_restaurant(user, restaurant):
    \"\"\"Angalia kama user ana ruhusa kwa mgahawa huu.

    Adjust hii kama permission model yako ni tofauti.
    \"\"\"
    if not user.is_authenticated:
        return False
    if user.is_staff or user.is_superuser:
        return True
    if getattr(user, "is_restaurant_manager", False):
        return True
    return getattr(restaurant, "owner_id", None) == user.id


@login_required
def restaurant_delivery_settings(request, restaurant_id):
    \"\"\"Restaurant owner/staff anaweka GPS + delivery radius kwa mgahawa.

    Inatumia Leaflet + OpenStreetMap (bure, hakuna API key).
    \"\"\"
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    if not user_can_manage_restaurant(request.user, restaurant):
        messages.error(request, "Hauna ruhusa kwa mgahawa huu.")
        return redirect("customer_app:dashboard")

    settings_obj, _ = RestaurantSettings.objects.get_or_create(restaurant=restaurant)

    if request.method == "POST":
        try:
            # ─── GPS ───
            lat_raw = (request.POST.get("latitude") or "").strip()
            lng_raw = (request.POST.get("longitude") or "").strip()

            if lat_raw and lng_raw:
                lat = Decimal(lat_raw)
                lng = Decimal(lng_raw)
                if not (Decimal("-90") <= lat <= Decimal("90")):
                    raise ValueError("Latitude lazima iwe kati ya -90 na 90.")
                if not (Decimal("-180") <= lng <= Decimal("180")):
                    raise ValueError("Longitude lazima iwe kati ya -180 na 180.")
                restaurant.latitude = lat
                restaurant.longitude = lng
            elif lat_raw or lng_raw:
                raise ValueError("Weka latitude NA longitude pamoja (au acha zote wazi).")
            else:
                restaurant.latitude = None
                restaurant.longitude = None

            # ─── Delivery ───
            settings_obj.delivery_enabled = request.POST.get("delivery_enabled") == "on"
            settings_obj.delivery_radius_km = Decimal(request.POST.get("delivery_radius_km") or "5")
            settings_obj.delivery_fee = Decimal(request.POST.get("delivery_fee") or "0")
            settings_obj.free_delivery_min_amount = Decimal(
                request.POST.get("free_delivery_min_amount") or "0"
            )

            if settings_obj.delivery_radius_km <= 0:
                raise ValueError("Radius lazima iwe zaidi ya 0 km.")
            if settings_obj.delivery_fee < 0:
                raise ValueError("Ada ya delivery haiwezi kuwa hasi.")

            restaurant.save(update_fields=["latitude", "longitude"])
            settings_obj.save()

            messages.success(request, "✅ Mipangilio ya delivery imehifadhiwa.")
            return redirect("restaurant_admin:delivery_settings", restaurant_id=restaurant.id)

        except (ValueError, InvalidOperation) as e:
            messages.error(request, f"❌ Hitilafu: {e}")

    return render(
        request,
        "core/restaurant_admin/delivery_settings.html",
        {"restaurant": restaurant, "settings": settings_obj},
    )
"""
    p.write_text(content, encoding="utf-8")
    print("[OK] core/views_restaurant_admin.py imeundwa")
