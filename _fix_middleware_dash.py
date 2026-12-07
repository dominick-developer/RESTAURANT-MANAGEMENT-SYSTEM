from pathlib import Path

p = Path("core/middleware_dashboard.py")
if p.exists():
    print("[SKIP] middleware_dashboard.py already exists")
    raise SystemExit(0)

p.write_text('''"""Middleware: redirect logged-in customers/staff to their correct dashboards."""
from django.shortcuts import redirect
from .models import CustomerAccount


class DashboardRedirectMiddleware:
    """Kama mtumiaji ameingia lakini yuko kwenye `/` au `/app/`, mpeleke dashboard yake."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Only on root and /app/ without query
        if request.user.is_authenticated and request.method == "GET":
            path = request.path
            if path in ("/", "/app/", "/app"):
                try:
                    if isinstance(request.user, CustomerAccount):
                        return redirect("customer_app:dashboard")
                    else:
                        # staff — home ina-handle (redirects to /dashboard/)
                        pass
                except Exception:
                    pass
        return self.get_response(request)
''', encoding="utf-8")
print("[OK] core/middleware_dashboard.py created")
