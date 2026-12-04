from django.urls import path
from . import views_customer_app as app
from . import views_customer_auth as customer_auth

app_name = "customer_app"

urlpatterns = [
    path("", app.app_home, name="app_home"),
    path("onboarding/", app.save_onboarding, name="save_onboarding"),
    path("order-now/", app.order_now_start, name="order_now"),
    path("order-now/queue/", app.queue_pick_restaurant, name="queue_pick"),
    path("order-now/queue/join/<uuid:restaurant_id>/", app.queue_join, name="queue_join"),
    path("order-now/queue/status/<uuid:ticket_id>/", app.queue_status, name="queue_status"),
    path("order-now/queue/cancel/<uuid:ticket_id>/", app.queue_cancel, name="queue_cancel"),
    path("order-now/delivery/", app.delivery_setup, name="delivery_setup"),
    path("order-now/delivery/confirm/", app.delivery_confirm, name="delivery_confirm"),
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
    path("settings/", app.settings_page, name="settings"),
    path("logout/", customer_auth.customer_logout, name="customer_logout"),
    path("my-location/", app.my_location, name="my_location"),
]
