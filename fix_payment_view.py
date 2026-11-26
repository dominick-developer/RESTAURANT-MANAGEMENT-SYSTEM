import re

path = "core/views.py"
content = open(path, encoding="utf-8").read()

old = '''@login_required
def payment_config(request):
    from .models import PaymentProviderConfig, Payment

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    methods = [m for m in Payment.METHODS if m[0] != "CASH"]
    for code, _label in methods:
        PaymentProviderConfig.objects.get_or_create(
            restaurant=restaurant, method=code, defaults={"enabled": False},
        )

    configs = {c.method: c for c in restaurant.payment_configs.all()}
    return render(request, "core/payment_config.html", {
        "restaurant": restaurant, "methods": methods, "configs": configs,
    })'''

new = '''@login_required
def payment_config(request):
    from .models import PaymentProviderConfig, Payment

    restaurant = _user_restaurant(request.user)
    if not _role_required(request.user, ["OWNER", "MANAGER"]):
        return HttpResponseForbidden("Ruhusa haitoshi.")

    methods_raw = [m for m in Payment.METHODS if m[0] != "CASH"]
    method_data = []
    for code, label in methods_raw:
        config, _ = PaymentProviderConfig.objects.get_or_create(
            restaurant=restaurant, method=code, defaults={"enabled": False},
        )
        method_data.append({"code": code, "label": label, "config": config})

    return render(request, "core/payment_config.html", {
        "restaurant": restaurant, "methods": method_data,
    })'''

if old in content:
    content = content.replace(old, new)
    open(path, "w", encoding="utf-8").write(content)
    print("OK: payment_config view updated")
else:
    print("SKIP: payment_config view not found (already updated?)")