from pathlib import Path

path = Path("core/urls.py")
content = path.read_text(encoding="utf-8")

# Add import
if "from . import landing_views" not in content:
    if "from . import legal_views" in content:
        content = content.replace(
            "from . import legal_views",
            "from . import legal_views\nfrom . import landing_views",
            1
        )
    else:
        content = content.replace(
            "from . import views",
            "from . import views\nfrom . import landing_views",
            1
        )
    print("[OK] landing_views import imeongezwa")

# Replace home() to show landing page for unauthenticated
if 'path("", views.home, name="home")' in content:
    content = content.replace(
        'path("", views.home, name="home")',
        'path("", views.home, name="home"),\n    path("welcome/", landing_views.landing_page, name="welcome")',
        1
    )

# Add landing page routes before the last ]
landing_urls = '''    # ═══ LANDING PAGE ═══
    path("welcome/", landing_views.landing_page, name="welcome"),
    path("request-installation/", landing_views.request_installation, name="request_installation"),
    path("request-installation/success/", landing_views.request_installation_success, name="request_installation_success"),
    path("request-demo/", landing_views.request_demo, name="request_demo"),
    path("request-demo/success/", landing_views.request_demo_success, name="request_demo_success"),

    # ═══ ADMIN REQUEST MANAGEMENT ═══
    path("platform/installation-requests/", landing_views.admin_installation_requests, name="admin_installation_requests"),
    path("platform/installation-requests/<int:request_id>/", landing_views.admin_installation_request_detail, name="admin_installation_request_detail"),
    path("platform/installation-requests/<int:request_id>/convert/", landing_views.admin_convert_to_restaurant, name="admin_convert_to_restaurant"),
    path("platform/demo-requests/", landing_views.admin_demo_requests, name="admin_demo_requests"),
]
'''

if "landing_views.landing_page" not in content:
    last_bracket = content.rfind("]")
    if last_bracket > 0:
        content = content[:last_bracket] + landing_urls
        path.write_text(content, encoding='utf-8')
        print("[OK] Landing URLs zimeongezwa")

# Verify
import ast
try:
    ast.parse(content)
    print("[OK] urls.py syntax OK")
except SyntaxError as e:
    print("[ERROR] urls.py: " + str(e))