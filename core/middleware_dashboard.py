"""
Middleware: redirect users kwenda dashboard yao sahihi.
Inazuia customers kuona staff dashboard na kinyume chake.
"""
from django.shortcuts import redirect
from django.utils.deprecation import MiddlewareMixin


# URL patterns za staff (zinahitaji User, sio CustomerAccount)
STAFF_URLS = [
    "/dashboard/",
    "/waiter/",
    "/kds/",
    "/cashier/",
    "/tables/",
    "/menu/",
    "/employees/",
    "/inventory/",
    "/recipes/",
    "/suppliers/",
    "/purchase-orders/",
    "/expenses/",
    "/reports/",
    "/profit/",
    "/devices/",
    "/shift/",
    "/notifications/",
    "/audit/",
    "/payment-config/",
]

# URL patterns za customer (zinahitaji CustomerAccount)
CUSTOMER_URLS = [
    "/app/",
]


class DashboardRedirectMiddleware(MiddlewareMixin):
    """
    Redirect users kwenda dashboard yao sahihi.
    """

    def process_request(self, request):
        # Skip kama hajalogin
        if not request.user.is_authenticated:
            return None

        path = request.path

        # Skip static, media, API, admin, public
        if any(path.startswith(prefix) for prefix in [
            "/static/", "/media/", "/api/",
            "/admin/", "/platform/", "/manage/",
            "/login/", "/logout/", "/signup/",
            "/terms/", "/privacy/", "/accept-terms/",
            "/order/", "/r/", "/m/",
            "/request-installation/", "/request-demo/",
            "/customer/login/", "/customer/register/",
            "/monitor/", "/welcome/", "/restaurants/",
        ]):
            return None

        # Kagua user type
        from core.models import CustomerAccount
        from django.contrib.auth import get_user_model
        User = get_user_model()

        is_customer = isinstance(request.user, CustomerAccount)
        is_staff_user = isinstance(request.user, User)

        # Customer akingia staff URL → redirect /app/dashboard/
        if is_customer:
            if any(path.startswith(p) for p in STAFF_URLS):
                return redirect("/app/dashboard/")
            return None

        # Staff akingia customer URL → redirect /dashboard/
        if is_staff_user:
            if any(path.startswith(p) for p in CUSTOMER_URLS):
                # Admin anaweza kuona vyote
                if getattr(request.user, "is_platform_admin", False):
                    return None
                return redirect("/dashboard/")
            return None

        return None