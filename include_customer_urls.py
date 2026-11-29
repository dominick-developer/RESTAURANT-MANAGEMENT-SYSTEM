from pathlib import Path
p = Path("config/urls.py")
c = p.read_text(encoding="utf-8")

if "core.customer_urls" in c:
    print("[SKIP] Already included")
else:
    # Ongeza path kabla ya include("core.urls")
    old = '    path("", include("core.urls")),'
    new = '''    path("customer/", include("core.customer_urls")),
    path("", include("core.urls")),'''
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] customer/ urls included in config/urls.py")
