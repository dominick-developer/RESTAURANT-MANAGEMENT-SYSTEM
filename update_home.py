from pathlib import Path

path = Path("core/views.py")
content = path.read_text(encoding="utf-8")

old = '''def home(request):
    if not request.user.is_authenticated:
        return redirect("login")
    if getattr(request.user, "is_platform_admin", False):
        return redirect("platform_dashboard")
    return redirect("dashboard")'''

new = '''def home(request):
    if not request.user.is_authenticated:
        from .landing_views import landing_page
        return landing_page(request)
    if getattr(request.user, "is_platform_admin", False):
        return redirect("platform_dashboard")
    return redirect("dashboard")'''

if old in content:
    content = content.replace(old, new, 1)
    path.write_text(content, encoding='utf-8')
    print("[OK] home() imesasishwa - landing page kwa public")
else:
    print("[WARN] home() haikupatikana kwa exact match - angalia manually")