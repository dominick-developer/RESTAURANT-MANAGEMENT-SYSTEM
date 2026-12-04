from pathlib import Path

p = Path("core/views_signup.py")
c = p.read_text(encoding="utf-8")

# Replace signup_customer na redirect tu
import re
old_signup = re.compile(
    r'@require_http_methods\(\["GET", "POST"\]\)\ndef signup_customer\(request\):.*?(?=\n@require_http_methods|\n\ndef |\Z)',
    re.DOTALL
)

new_signup = '''@require_http_methods(["GET"])
def signup_customer(request):
    """Redirect to onboarding wizard (single flow)."""
    from django.shortcuts import redirect
    next_param = request.GET.get("next", "")
    if next_param:
        return redirect(f"/app/onboarding/?next={next_param}")
    return redirect("/app/onboarding/")


'''
c = old_signup.sub(new_signup, c, count=1)
p.write_text(c, encoding="utf-8")
print("[OK] signup_customer → redirects to /app/onboarding/")
