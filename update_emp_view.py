import re

path = "core/views.py"
content = open(path, encoding="utf-8").read()

old = '''@login_required
def employees_view(request):
    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    employees = restaurant.employees.select_related("user").order_by("role", "user__full_name")
    return render(request, "core/employees.html", {"restaurant": restaurant, "employees": employees})'''

new = '''@login_required
def employees_view(request):
    from django.db.models import Q, Count

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    role_filter = request.GET.get("role", "")
    status_filter = request.GET.get("status", "")
    search = request.GET.get("q", "").strip()

    employees = restaurant.employees.select_related("user").order_by(
        # Owner kwanza, kisha Manager, n.k.
        "role", "user__full_name"
    )

    if role_filter:
        employees = employees.filter(role=role_filter)
    if status_filter:
        employees = employees.filter(status=status_filter)
    if search:
        employees = employees.filter(
            Q(user__full_name__icontains=search) |
            Q(user__email__icontains=search) |
            Q(user__phone__icontains=search)
        )

    # Stats (kutoka employees WOTE wa restaurant, bila filter)
    all_employees = restaurant.employees.all()
    stats = {
        "total": all_employees.count(),
        "active": all_employees.filter(status="ACTIVE").count(),
        "owner": all_employees.filter(role="OWNER").count(),
        "roles": len(set(all_employees.values_list("role", flat=True))),
    }

    return render(request, "core/employees.html", {
        "restaurant": restaurant,
        "employees": employees,
        "stats": stats,
        "role_filter": role_filter,
        "status_filter": status_filter,
        "search": search,
    })'''

if old in content:
    content = content.replace(old, new)
    open(path, "w", encoding="utf-8").write(content)
    print("OK: employees_view imesasishwa")
else:
    print("SKIP: employees_view haikupatikana au tayari imesasishwa")