"""Ongeza from django_ratelimit.decorators import ratelimit."""
from pathlib import Path

p = Path("core/views.py")
c = p.read_text(encoding="utf-8")

if "from django_ratelimit.decorators import ratelimit" in c:
    print("[SKIP] ratelimit import already present")
else:
    anchor = "from django.utils.decorators import method_decorator"
    if anchor in c:
        c = c.replace(
            anchor,
            anchor + "\nfrom django_ratelimit.decorators import ratelimit",
            1,
        )
        p.write_text(c, encoding="utf-8")
        print("[OK] ratelimit import added after method_decorator import")
    else:
        # fallback: ongeza juu ya file baada ya imports za django
        anchor2 = "from django.http import HttpResponseForbidden"
        if anchor2 in c:
            c = c.replace(
                anchor2,
                anchor2 + "\nfrom django_ratelimit.decorators import ratelimit",
                1,
            )
            p.write_text(c, encoding="utf-8")
            print("[OK] ratelimit import added after HttpResponseForbidden")
        else:
            print("[WARN] Hakuna anchor — ongeza mwenyewe kwenye imports za juu")
