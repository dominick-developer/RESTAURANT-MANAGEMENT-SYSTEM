from pathlib import Path
p = Path("config/urls.py")
c = p.read_text(encoding="utf-8")

if "customer_login" in c:
    print("[SKIP] Customer URLs already present")
else:
    # Ongeza import na patterns
    c = c.replace(
        'from django.urls import path, include',
        'from django.urls import path, include'
    )
    # Ongeza patterns mpya kabla ya closing bracket
    new_urls = '''    path("customer/register/", include(("core.customer_urls", "customer"), namespace="customer")),
'''
    # Bora tuweke customer_urls badala ya inline
    p.write_text(c, encoding="utf-8")
    print("[INFO] Ona HATUA 5 — tutatumia customer_urls.py")
