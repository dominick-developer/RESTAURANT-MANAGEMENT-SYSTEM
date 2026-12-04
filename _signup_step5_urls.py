from pathlib import Path

# Ongeza kwenye config/urls.py
p = Path("config/urls.py")
c = p.read_text(encoding="utf-8")

if "signup_choice" in c:
    print("[SKIP] Signup URLs already in config/urls.py")
else:
    # Import
    if "from core import views_signup" not in c:
        c = c.replace(
            "from django.urls import path, include",
            "from django.urls import path, include\nfrom core import views_signup",
            1,
        )
    
    # Add paths (kabla ya `path("customer/", include(...))`)
    old = '    path("customer/", include("core.customer_urls")),'
    new = '''    path("signup/", views_signup.signup_choice, name="signup_choice"),
    path("signup/customer/", views_signup.signup_customer, name="signup_customer"),
    path("signup/owner/", views_signup.signup_owner, name="signup_owner"),
    path("signup/employee/", views_signup.signup_employee, name="signup_employee"),
    path("customer/", include("core.customer_urls")),'''
    if old in c:
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] Signup URLs added")
    else:
        print("[WARN] Anchor not found — ongeza manually kwenye config/urls.py")
