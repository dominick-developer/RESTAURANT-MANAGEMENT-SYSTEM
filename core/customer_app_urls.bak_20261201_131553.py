from django.urls import path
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
    path("order/<uuid:order_id>/reorder/", app.reorder, name="reorder"),
    path("order/<uuid:order_id>/success/", app.order_success, name="order_success"),
    path("scan-qr/process/", app.scan_qr_process, name="scan_qr_process"),
    path("scan-qr/", app.scan_qr, name="scan_qr"),
    path("delivery/", app.delivery_browse, name="delivery_browse"),
    path("explore/", app.explore, name="explore"),
    path("my-orders/", app.my_orders, name="my_orders"),
    path("favorites/", app.favorites, name="favorites"),
    path("rewards/", app.rewards, name="rewards"),
    path("support/", app.support, name="support"),
]
