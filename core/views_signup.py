"""Signup flow: choice → customer/owner/employee."""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.views.decorators.http import require_http_methods
from .models import CustomerAccount, Restaurant


def signup_choice(request):
    """Ukurasa wa kuchagua aina ya mtumiaji."""
    return render(request, "core/signup/choice.html")


@require_http_methods(["GET"])
def signup_customer(request):
    """Redirect to onboarding wizard (single flow)."""
    from django.shortcuts import redirect
    next_param = request.GET.get("next", "")
    if next_param:
        return redirect(f"/app/onboarding/?next={next_param}")
    return redirect("/app/onboarding/")




def signup_owner(request):
    """Info page kwa mwanzilishi — contact + preview."""
    restaurants = Restaurant.objects.filter(status="ACTIVE").order_by("name")[:6]
    return render(request, "core/signup/owner.html", {"restaurants": restaurants})


def signup_employee(request):
    """Info page kwa mfanyakazi."""
    return render(request, "core/signup/employee.html")
