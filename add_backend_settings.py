from pathlib import Path
p = Path("config/settings.py")
c = p.read_text(encoding="utf-8")

if "MultiModelBackend" in c:
    print("[SKIP] Backend already configured")
else:
    c = c.rstrip() + '''

# Customer + Staff authentication
AUTHENTICATION_BACKENDS = [
    "core.auth_backends.MultiModelBackend",
]
'''
    p.write_text(c, encoding="utf-8")
    print("[OK] MultiModelBackend added to settings")
