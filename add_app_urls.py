from pathlib import Path

Path("core/customer_app_urls.py").write_text('''from django.urls import path
from . import views_customer_app as app

app_name = "customer_app"

urlpatterns = [
    path("", app.app_home, name="app_home"),
    path("onboarding/", app.save_onboarding, name="save_onboarding"),
    path("dashboard/", app.dashboard, name="dashboard"),
    path("r/<uuid:restaurant_id>/", app.preorder_menu, name="preorder_menu"),
    path("r/<uuid:restaurant_id>/add/<uuid:item_id>/", app.preorder_add, name="preorder_add"),
    path("r/<uuid:restaurant_id>/cart/", app.preorder_cart, name="preorder_cart"),
    path("r/<uuid:restaurant_id>/checkout/", app.preorder_checkout, name="preorder_checkout"),
    path("order/<uuid:order_id>/success/", app.order_success, name="order_success"),
]
''', encoding="utf-8")
print("[OK] core/customer_app_urls.py")

# Include kwenye config/urls.py
p = Path("config/urls.py")
c = p.read_text(encoding="utf-8")
if "customer_app_urls" not in c:
    old = '    path("customer/", include("core.customer_urls")),'
    new = '    path("customer/", include("core.customer_urls")),\n    path("app/", include("core.customer_app_urls")),'
    if old in c:
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] /app/ URLs zimeongezwa")
    else:
        print("[WARN] Anchor not found — ongeza manually")
else:
    print("[SKIP] URLs tayari zipo")
