"""Awamu 2 - make admin path configurable via settings.ADMIN_PATH."""
from pathlib import Path

p = Path("config/urls.py")
c = p.read_text(encoding="utf-8")

old = '    path("admin/", admin.site.urls),'
new = '    path(settings.ADMIN_PATH, admin.site.urls),'

if 'settings.ADMIN_PATH' in c:
    print("[SKIP] urls.py already uses settings.ADMIN_PATH")
elif old in c:
    p.write_text(c.replace(old, new, 1), encoding="utf-8")
    print("[OK] urls.py uses settings.ADMIN_PATH")
else:
    print("[WARN] admin path pattern not found — inspect urls.py")
