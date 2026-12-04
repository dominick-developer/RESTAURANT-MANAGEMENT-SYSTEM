from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")
p = Path("config/settings.py")
b = p.with_suffix(f".bak_{ts}.py")
b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
print(f"[OK] Backup: {b.name}")

c = p.read_text(encoding="utf-8")

# Check if AuthenticationMiddleware already exists
if "django.contrib.auth.middleware.AuthenticationMiddleware" in c:
    print("[SKIP] AuthenticationMiddleware tayari ipo")
else:
    # Find MIDDLEWARE block and add AuthenticationMiddleware before MultiModelAuthMiddleware
    old = '''    "django.middleware.csrf.CsrfViewMiddleware",
    "core.auth_backends.MultiModelAuthMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",'''
    new = '''    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "core.auth_backends.MultiModelAuthMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",'''
    
    if old in c:
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] AuthenticationMiddleware imeongezwa kabla ya MultiModelAuthMiddleware")
    else:
        print("[WARN] Pattern haipo — angalia MIDDLEWARE manually")
        print("       Ongeza hii kabla ya core.auth_backends.MultiModelAuthMiddleware:")
        print("       'django.contrib.auth.middleware.AuthenticationMiddleware',")

# Verify
if "django.contrib.auth.middleware.AuthenticationMiddleware" in c:
    print("[OK] Verify: AuthenticationMiddleware ipo kwenye MIDDLEWARE")
else:
    print("[ERROR] Bado haipo — angalia manually")
