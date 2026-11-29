from pathlib import Path
p = Path("core/views.py")
c = p.read_text(encoding="utf-8")

old = '''    def get_success_url(self):
        user = self.request.user
        if getattr(user, "is_platform_admin", False):
            return "/platform/"
        return super().get_success_url()'''

new = '''    def get_success_url(self):
        user = self.request.user
        if getattr(user, "is_platform_admin", False):
            return "/platform/"

        # Kwa OWNER/MANAGER, kila wakati dashboard (isipokuwa walikuwa wanaenda
        # eneo maalum la staff kama /platform/)
        try:
            role = user.employee.role
            if role in ("OWNER", "MANAGER"):
                next_url = self.get_redirect_url()
                if next_url and next_url.startswith("/platform/"):
                    return next_url
                return "/dashboard/"
        except Exception:
            pass

        return super().get_success_url()'''

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] LoginView: OWNER/MANAGER -> /dashboard/ default")
elif new.split("\n")[0] in c and "OWNER/MANAGER" in c:
    print("[SKIP] Already updated")
else:
    print("[WARN] Pattern not matched — angalia LoginView manually")
