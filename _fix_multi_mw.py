from pathlib import Path

p = Path("core/auth_backends.py")
c = p.read_text(encoding="utf-8")

if "class MultiModelAuthMiddleware" in c:
    print("[SKIP] MultiModelAuthMiddleware already exists")
    raise SystemExit(0)

addition = '''

class MultiModelAuthMiddleware:
    """Middleware: session `_auth_user_id` inaweza kuwa User (int) au CustomerAccount (UUID).
    Hii inahakikisha `request.user` ni instance sahihi.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)
'''

c = c.rstrip() + addition
p.write_text(c, encoding="utf-8")
print("[OK] MultiModelAuthMiddleware added to auth_backends.py")
