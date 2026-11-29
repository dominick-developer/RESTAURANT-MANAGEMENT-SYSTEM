"""Awamu 2 - remove duplicate get_success_url in LoginView."""
from pathlib import Path

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")

dup = (
    '    def get_success_url(self):\n'
    '        user = self.request.user\n'
    '        if getattr(user, "is_platform_admin", False):\n'
    '            return "/platform/"\n'
    '        return super().get_success_url()\n'
    '\n'
    '    def get_success_url(self):\n'
    '        user = self.request.user\n'
    '        if getattr(user, "is_platform_admin", False):\n'
    '            return "/platform/"\n'
    '        return super().get_success_url()'
)
single = (
    '    def get_success_url(self):\n'
    '        user = self.request.user\n'
    '        if getattr(user, "is_platform_admin", False):\n'
    '            return "/platform/"\n'
    '        return super().get_success_url()'
)
if dup in c:
    p.write_text(c.replace(dup, single, 1), encoding="utf-8")
    print("[OK] Removed duplicate get_success_url in LoginView")
elif c.count("    def get_success_url(self):") == 1:
    print("[SKIP] Only one get_success_url — already clean")
else:
    n = c.count("    def get_success_url(self):")
    print(f"[WARN] Found {n} get_success_url definitions — inspect manually")
