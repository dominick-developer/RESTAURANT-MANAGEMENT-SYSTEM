from pathlib import Path
p = Path("core/customer_urls.py")
content = '''from django.urls import path
from . import views_customer_auth as auth

urlpatterns = [
    path("register/", auth.customer_register, name="customer_register"),
    path("login/", auth.customer_login, name="customer_login"),
    path("logout/", auth.customer_logout, name="customer_logout"),
    path("profile/", auth.customer_profile, name="customer_profile"),
]
'''
p.write_text(content, encoding="utf-8")
print(f"[OK] {p} created")
