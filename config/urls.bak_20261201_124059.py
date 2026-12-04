from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path(settings.ADMIN_PATH, admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("customer/", include("core.customer_urls")),
    path("app/", include("core.customer_app_urls")),
    path("", include("core.urls")),
    path("orders/", views_customer_app.my_orders, name="my_orders"),
    path("scan-qr/", views_customer_app.scan_qr, name="scan_qr"),
    path("scan-qr/process/", views_customer_app.scan_qr_process, name="scan_qr_process"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)