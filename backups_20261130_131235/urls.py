from django.urls import path
from django.contrib.auth.decorators import login_required
from . import views
from . import views_customer
from . import platform_views
from . import api_views
from . import payment_views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),

    # ÃÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'
    # PLATFORM ADMIN (super admin)
    # ÃÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'
    path("platform/", platform_views.platform_dashboard, name="platform_dashboard"),
    path("platform/restaurants/", platform_views.platform_restaurants, name="platform_restaurants"),
    path("platform/restaurants/<uuid:restaurant_id>/", platform_views.platform_restaurant_detail, name="platform_restaurant_detail"),
    path("platform/restaurants/<uuid:restaurant_id>/<str:action>/", platform_views.platform_restaurant_action, name="platform_restaurant_action"),
    path("platform/users/", platform_views.platform_users, name="platform_users"),
    path("platform/audit/", platform_views.platform_audit, name="platform_audit"),

    # ÃÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'
    # PUBLIC
    # ÃÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'
    path("m/<uuid:restaurant_id>/", views.public_menu, name="public_menu"),

    # ÃÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'
    # CUSTOMER QR FLOW
    # ÃÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'
    path("order/<uuid:token>/", views_customer.order_menu, name="order_menu"),
    path("order/<uuid:token>/add/<uuid:item_id>/", views_customer.order_add, name="order_add"),
    path("order/<uuid:token>/cart/", views_customer.order_cart, name="order_cart"),
    path("order/<uuid:token>/checkout/", views_customer.order_checkout, name="order_checkout"),
    path("order/confirmation/<uuid:order_id>/", views_customer.order_confirmation, name="order_confirmation"),
    path("order/<uuid:order_id>/pay-now/", views_customer.pay_now, name="pay_now"),
    path("azampay/callback/", views_customer.azampay_callback, name="azampay_callback"),
    path("order/track/<uuid:session_token>/", views_customer.order_track, name="order_track"),
    path("order/receipt/<uuid:order_id>/", views.order_receipt, name="order_receipt"),

    # ÃÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'
    # RESTAURANT STAFF
    # ÃÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'ÃƒÆ'¢âââ€Å¡Ã'¬Ã'¢Ãâ€Å¡Ãƒâ€šÃ'
    path("dashboard/", views.dashboard, name="dashboard"),
    path("monitor/", views.manager_monitor, name="manager_monitor"),
    path("waiter/", views.waiter_dashboard, name="waiter_dashboard"),
    path("kds/", views.kds_dashboard, name="kds_dashboard"),
    path("kds/order/<uuid:order_id>/advance/", views.kds_advance, name="kds_advance"),
    path("cashier/", views.cashier_dashboard, name="cashier_dashboard"),
    path("cashier/order/<uuid:order_id>/confirm-cash/", views.confirm_cash, name="confirm_cash"),
    path("table/<uuid:table_id>/close/", login_required(views_customer.close_table), name="close_table"),
    path("reports/", views.reports, name="reports"),
    path("profit/", views.profit_report, name="profit_report"),

    # Settings
    path("settings/", views.settings_view, name="settings_view"),

    # Tables
    path("tables/", views.tables_view, name="tables_view"),
    path("tables/create/", views.table_create, name="table_create"),
    path("tables/<uuid:table_id>/delete/", views.table_delete, name="table_delete"),
    path("tables/print-qrs/", views.table_print_qrs, name="table_print_qrs"),

    # Menu
    path("menu/", views.menu_view, name="menu_view"),
    path("menu/create/", views.menu_item_create, name="menu_item_create"),
    path("menu/categories/create/", views.menu_category_create, name="menu_category_create"),
    path("menu/categories/<uuid:cat_id>/edit/", views.menu_category_edit, name="menu_category_edit"),
    path("menu/categories/<uuid:cat_id>/delete/", views.menu_category_delete, name="menu_category_delete"),
    path("menu/<uuid:item_id>/edit/", views.menu_item_edit, name="menu_item_edit"),
    path("menu/<uuid:item_id>/toggle/", views.menu_item_toggle, name="menu_item_toggle"),

    # Customers
    path("customers/", views.customers_view, name="customers_view"),

    # Employees
    path("employees/", views.employees_view, name="employees_view"),
    path("employees/create/", views.employee_create, name="employee_create"),
    path("employees/<int:emp_id>/edit/", views.employee_edit, name="employee_edit"),
    path("employees/<int:emp_id>/toggle/", views.employee_toggle, name="employee_toggle"),

    # Cashier Shifts
    path("shift/", views.my_shift, name="my_shift"),
    path("shift/open/", views.shift_open, name="shift_open"),
    path("shift/<int:shift_id>/close/", views.shift_close, name="shift_close"),
    path("shift/<int:shift_id>/reconciliation/", views.shift_reconciliation, name="shift_reconciliation"),

    # Notifications
    path("notifications/", views.notifications_view, name="notifications_view"),
    path("notifications/<int:notif_id>/open/", views.notification_open, name="notification_open"),
    path("notifications/mark-all/", views.notifications_mark_all, name="notifications_mark_all"),

    # Audit
    path("audit/", views.audit_view, name="audit_view"),

    # Inventory
    path("inventory/", views.inventory_view, name="inventory_view"),
    path("inventory/create/", views.inventory_item_create, name="inventory_item_create"),
    path("inventory/<uuid:item_id>/edit/", views.inventory_item_edit, name="inventory_item_edit"),
    path("inventory/<uuid:item_id>/tx/", views.inventory_transaction_create, name="inventory_transaction_create"),
    path("inventory/transactions/", views.inventory_transactions_list, name="inventory_transactions"),

    # Recipes
    path("recipes/", views.recipes_view, name="recipes_view"),
    path("recipes/<uuid:item_id>/edit/", views.recipe_edit, name="recipe_edit"),

    # Suppliers & POs
    path("suppliers/", views.suppliers_view, name="suppliers_view"),
    path("suppliers/create/", views.supplier_create, name="supplier_create"),
    path("purchase-orders/", views.purchase_orders_view, name="purchase_orders_view"),
    path("purchase-orders/<uuid:po_id>/receive/", views.purchase_order_receive, name="purchase_order_receive"),

    # Expenses
    path("expenses/", views.expenses_view, name="expenses_view"),
    path("expenses/create/", views.expense_create, name="expense_create"),
    path("expenses/<uuid:expense_id>/approve/", views.expense_approve, name="expense_approve"),

    # Payment Config
    path("payment-config/", views.payment_config, name="payment_config"),
    path("payment-config/<str:method>/save/", views.payment_config_save, name="payment_config_save"),
    # ââ€Â¢Ã'Ã¢â€Â¢Ã'Ã¢â€Â¢Ã' API ENDPOINTS (Real-time) ââ€Â¢Ã'Ã¢â€Â¢Ã'Ã¢â€Â¢Ã'
    path("api/kds/orders/", api_views.api_kds_orders, name="api_kds_orders"),
    path("api/orders/<uuid:order_id>/advance/", api_views.api_order_advance, name="api_order_advance"),
    path("api/waiter/orders/", api_views.api_waiter_orders, name="api_waiter_orders"),
    path("api/manager/stats/", api_views.api_manager_stats, name="api_manager_stats"),
    path("api/heartbeat/", api_views.api_heartbeat, name="api_heartbeat"),
    path("api/items/<uuid:item_id>/status/", api_views.api_item_status_update, name="api_item_status_update"),
    path("api/call-waiter/<uuid:token>/", api_views.api_call_waiter, name="api_call_waiter"),
    path("api/notifications/<int:notif_id>/resolve/", api_views.api_resolve_call, name="api_resolve_call"),
    path("api/manager/delayed/", api_views.api_manager_delayed, name="api_manager_delayed"),
    # ═══ DEVICE MANAGEMENT ═══
    path("devices/", views.devices_view, name="devices_view"),
    path("devices/create/", views.device_create, name="device_create"),
    path("devices/<uuid:device_id>/edit/", views.device_edit, name="device_edit"),
    path("devices/<uuid:device_id>/toggle/", views.device_toggle, name="device_toggle"),
    path("devices/<uuid:device_id>/delete/", views.device_delete, name="device_delete"),
    path("devices/<uuid:device_id>/qr/", views.device_print_qr, name="device_print_qr"),
]