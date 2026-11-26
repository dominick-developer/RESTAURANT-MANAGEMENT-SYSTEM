import re

path = "core/views.py"
content = open(path, encoding="utf-8").read()

# 1. Update LoginView to redirect platform admins to /platform/
old_login = '''class LoginView(BaseLoginView):
    template_name = "core/login.html"'''

new_login = '''class LoginView(BaseLoginView):
    template_name = "core/login.html"

    def get_success_url(self):
        user = self.request.user
        if getattr(user, "is_platform_admin", False):
            return "/platform/"
        return super().get_success_url()'''

if old_login in content:
    content = content.replace(old_login, new_login, 1)
    print("OK: LoginView imesasishwa")

# 2. Update home() to redirect based on role
old_home = '''def home(request):
    return redirect("dashboard" if request.user.is_authenticated else "login")'''

new_home = '''def home(request):
    if not request.user.is_authenticated:
        return redirect("login")
    if getattr(request.user, "is_platform_admin", False):
        return redirect("platform_dashboard")
    return redirect("dashboard")'''

if old_home in content:
    content = content.replace(old_home, new_home, 1)
    print("OK: home() imesasishwa")

open(path, "w", encoding="utf-8").write(content)