"""Landing page & installation request views."""
import json
from datetime import datetime
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.db import transaction
from django.db.models import Q, Count

from .models import (
    InstallationRequest, InstallationRequestConsent,
    InstallationRequestNote, InstallationRequestStatusHistory,
    DemoRequest, LandingPageSettings, Restaurant, RestaurantSettings,
    User,
)


def _get_settings():
    settings, _ = LandingPageSettings.objects.get_or_create(pk=1)
    return settings


def _require_platform_admin(request):
    return request.user.is_authenticated and getattr(request.user, "is_platform_admin", False)


# ═══════════════════════════════════════════════════
# PUBLIC
# ═══════════════════════════════════════════════════

def landing_page(request):
    settings = _get_settings()
    return render(request, "landing/landing.html", {
        "settings": settings,
    })


# ═══════════════════════════════════════════════════
# INSTALLATION REQUEST
# ═══════════════════════════════════════════════════

def request_installation(request):
    settings = _get_settings()

    if request.method == "POST":
        try:
            data = request.POST
            required = [
                "business_name", "business_type", "country",
                "number_of_tables_range", "number_of_branches",
                "region", "city", "street", "physical_address", "nearby_landmark",
                "contact_full_name", "contact_position", "primary_phone", "email",
                "preferred_contact_method", "preferred_package", "equipment_preference",
            ]
            missing = [f for f in required if not data.get(f, "").strip()]
            if missing:
                return JsonResponse({"success": False, "error": "Missing: " + ", ".join(missing)}, status=400)

            if data.get("terms_accepted") != "on" or data.get("privacy_acknowledged") != "on":
                return JsonResponse({"success": False, "error": "You must accept Terms and Privacy"}, status=400)

            services = data.getlist("requested_services")
            services_json = json.dumps(services) if services else "[]"

            preferred_date = data.get("preferred_installation_date", "").strip()
            preferred_date_obj = None
            if preferred_date:
                try:
                    preferred_date_obj = datetime.strptime(preferred_date, "%Y-%m-%d").date()
                except ValueError:
                    pass

            whatsapp_same = data.get("whatsapp_same_as_primary") == "on"
            whatsapp_phone = data.get("primary_phone", "").strip() if whatsapp_same else data.get("whatsapp_phone", "").strip()

            with transaction.atomic():
                req = InstallationRequest.objects.create(
                    business_name=data.get("business_name", "").strip(),
                    business_type=data.get("business_type", ""),
                    country=data.get("country", "Tanzania").strip(),
                    number_of_tables_range=data.get("number_of_tables_range", ""),
                    number_of_branches=data.get("number_of_branches", ""),
                    requested_services=services_json,
                    region=data.get("region", "").strip(),
                    city=data.get("city", "").strip(),
                    district=data.get("district", "").strip(),
                    ward=data.get("ward", "").strip(),
                    street=data.get("street", "").strip(),
                    building_or_plot_number=data.get("building_or_plot_number", "").strip(),
                    physical_address=data.get("physical_address", "").strip(),
                    nearby_landmark=data.get("nearby_landmark", "").strip(),
                    google_maps_url=data.get("google_maps_url", "").strip(),
                    contact_full_name=data.get("contact_full_name", "").strip(),
                    contact_position=data.get("contact_position", ""),
                    primary_phone=data.get("primary_phone", "").strip(),
                    whatsapp_phone=whatsapp_phone,
                    whatsapp_same_as_primary=whatsapp_same,
                    email=data.get("email", "").strip().lower(),
                    alternative_phone=data.get("alternative_phone", "").strip(),
                    preferred_contact_method=data.get("preferred_contact_method", ""),
                    preferred_package=data.get("preferred_package", ""),
                    equipment_preference=data.get("equipment_preference", ""),
                    preferred_installation_date=preferred_date_obj,
                    preferred_contact_time=data.get("preferred_contact_time", ""),
                    additional_requirements=data.get("additional_requirements", "").strip(),
                    status="PENDING_REVIEW",
                )

                InstallationRequestConsent.objects.create(
                    request=req,
                    terms_accepted=True,
                    privacy_acknowledged=True,
                    marketing_consent=data.get("marketing_consent") == "on",
                )

                InstallationRequestStatusHistory.objects.create(
                    request=req,
                    previous_status="",
                    new_status="PENDING_REVIEW",
                    change_reason="Request submitted",
                )

            return JsonResponse({
                "success": True,
                "reference": req.request_reference,
                "redirect_url": "/request-installation/success/?ref=" + req.request_reference,
            })
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return render(request, "landing/request_installation.html", {"settings": settings})


def request_installation_success(request):
    ref = request.GET.get("ref", "")
    req = InstallationRequest.objects.filter(request_reference=ref).first()
    return render(request, "landing/request_success.html", {"request": req, "reference": ref})


# ═══════════════════════════════════════════════════
# DEMO REQUEST
# ═══════════════════════════════════════════════════

def request_demo(request):
    if request.method == "POST":
        try:
            data = request.POST
            required = ["full_name", "business_name", "phone", "email", "preferred_demo_method"]
            missing = [f for f in required if not data.get(f, "").strip()]
            if missing:
                messages.error(request, "Missing: " + ", ".join(missing))
                return redirect("request_demo")

            preferred_date_obj = None
            if data.get("preferred_date", "").strip():
                try:
                    preferred_date_obj = datetime.strptime(data.get("preferred_date"), "%Y-%m-%d").date()
                except ValueError:
                    pass

            DemoRequest.objects.create(
                full_name=data.get("full_name", "").strip(),
                business_name=data.get("business_name", "").strip(),
                country=data.get("country", "Tanzania").strip(),
                phone=data.get("phone", "").strip(),
                email=data.get("email", "").strip().lower(),
                preferred_demo_method=data.get("preferred_demo_method", ""),
                preferred_date=preferred_date_obj,
                additional_message=data.get("additional_message", "").strip(),
            )
            messages.success(request, "Demo request submitted successfully.")
            return redirect("request_demo_success")
        except Exception as e:
            messages.error(request, "Error: " + str(e))

    return render(request, "landing/request_demo.html")


def request_demo_success(request):
    return render(request, "landing/demo_success.html")


# ═══════════════════════════════════════════════════
# ADMIN – REQUEST MANAGEMENT
# ═══════════════════════════════════════════════════

@login_required
def admin_installation_requests(request):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Platform admin only.")

    qs = InstallationRequest.objects.all()
    status_filter = request.GET.get("status", "")
    search = request.GET.get("q", "").strip()

    if status_filter:
        qs = qs.filter(status=status_filter)
    if search:
        qs = qs.filter(
            Q(business_name__icontains=search) |
            Q(request_reference__icontains=search) |
            Q(contact_full_name__icontains=search) |
            Q(email__icontains=search) |
            Q(primary_phone__icontains=search)
        )

    stats = {
        "total": InstallationRequest.objects.count(),
        "pending": InstallationRequest.objects.filter(status="PENDING_REVIEW").count(),
        "contacted": InstallationRequest.objects.filter(status="CONTACTED").count(),
        "approved": InstallationRequest.objects.filter(status="APPROVED").count(),
        "installed": InstallationRequest.objects.filter(status="INSTALLED").count(),
    }

    return render(request, "landing/admin_requests.html", {
        "requests": qs,
        "stats": stats,
        "status_filter": status_filter,
        "search": search,
        "statuses": InstallationRequest.STATUSES,
    })


@login_required
def admin_installation_request_detail(request, request_id):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Platform admin only.")

    req = get_object_or_404(InstallationRequest, id=request_id)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "update_status":
            new_status = request.POST.get("status")
            reason = request.POST.get("reason", "")
            if new_status and new_status != req.status:
                old_status = req.status
                req.status = new_status
                req.save()
                InstallationRequestStatusHistory.objects.create(
                    request=req,
                    previous_status=old_status,
                    new_status=new_status,
                    changed_by=request.user,
                    change_reason=reason,
                )
                messages.success(request, "Status updated to " + new_status)

        elif action == "add_note":
            note = request.POST.get("note", "").strip()
            if note:
                InstallationRequestNote.objects.create(request=req, admin=request.user, note=note)
                messages.success(request, "Note added.")

        elif action == "assign":
            admin_id = request.POST.get("admin_id")
            if admin_id:
                admin = User.objects.filter(id=admin_id, is_platform_admin=True).first()
                if admin:
                    req.assigned_admin = admin
                    req.save()
                    messages.success(request, "Assigned to " + admin.full_name)

        return redirect("admin_installation_request_detail", request_id=req.id)

    try:
        services = json.loads(req.requested_services) if req.requested_services else []
    except Exception:
        services = []

    admins = User.objects.filter(is_platform_admin=True)

    return render(request, "landing/admin_request_detail.html", {
        "req": req,
        "services": services,
        "notes": req.notes.all(),
        "status_history": req.status_history.all(),
        "admins": admins,
        "statuses": InstallationRequest.STATUSES,
        "consent": getattr(req, "consent", None),
    })


@login_required
def admin_convert_to_restaurant(request, request_id):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Platform admin only.")

    req = get_object_or_404(InstallationRequest, id=request_id)

    if req.converted_restaurant:
        messages.warning(request, "Already converted to: " + req.converted_restaurant.name)
        return redirect("admin_installation_request_detail", request_id=req.id)

    if req.status != "APPROVED":
        messages.error(request, "Only APPROVED requests can be converted.")
        return redirect("admin_installation_request_detail", request_id=req.id)

    if request.method == "POST":
        with transaction.atomic():
            restaurant = Restaurant.objects.create(
                name=req.business_name,
                category=req.business_type if req.business_type in dict(Restaurant.CATEGORIES) else "RESTAURANT",
                description=req.additional_requirements or "",
                address=req.street + ", " + req.ward + ", " + req.district,
                region=req.region,
                district=req.district or req.city,
                phone=req.primary_phone,
                email=req.email,
                status="ACTIVE",
            )
            RestaurantSettings.objects.create(restaurant=restaurant)

            req.converted_restaurant = restaurant
            req.status = "INSTALLED"
            req.save()

            InstallationRequestStatusHistory.objects.create(
                request=req,
                previous_status="APPROVED",
                new_status="INSTALLED",
                changed_by=request.user,
                change_reason="Converted to restaurant: " + restaurant.name,
            )

        messages.success(request, "Restaurant created: " + restaurant.name)
        return redirect("admin_installation_request_detail", request_id=req.id)

    return render(request, "landing/admin_convert.html", {"req": req})


@login_required
def admin_demo_requests(request):
    if not _require_platform_admin(request):
        return HttpResponseForbidden("Platform admin only.")

    demos = DemoRequest.objects.all()
    return render(request, "landing/admin_demos.html", {"demos": demos})

# ═══════════════════════════════════════════════════
# PUBLIC RESTAURANTS LIST
# ═══════════════════════════════════════════════════

def restaurants_list(request):
    """Public list ya restaurants zote active zinazotumia mfumo."""
    from .models import Restaurant

    restaurants = Restaurant.objects.filter(status="ACTIVE").order_by("name")

    # Ongeza info ya public menu availability
    for r in restaurants:
        r.has_public_menu = r.menu_items.filter(
            active=True, availability="AVAILABLE"
        ).exists()

    return render(request, "landing/restaurants_list.html", {
        "restaurants": restaurants,
        "total": restaurants.count(),
        "settings": _get_settings(),
    })
