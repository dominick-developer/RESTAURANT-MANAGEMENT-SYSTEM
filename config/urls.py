from django.contrib import admin
from django.urls import path, include
from core import views_signup
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path(settings.ADMIN_PATH, admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("signup/", views_signup.signup_choice, name="signup_choice"),
    path("signup/customer/", views_signup.signup_customer, name="signup_customer"),
    path("signup/owner/", views_signup.signup_owner, name="signup_owner"),
    path("signup/employee/", views_signup.signup_employee, name="signup_employee"),
    path("customer/", include("core.customer_urls")),
    path("app/", include("core.customer_app_urls")),
    path("", include("core.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)