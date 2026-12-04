from pathlib import Path

# ═══ Fix customer/login.html ═══
p = Path("templates/core/customer/login.html")
c = p.read_text(encoding="utf-8")
orig = c

broken = '''<input type="hidden" name="next" value="{{ request.GET.next|default:request.POST.next|default: }}">'''
fixed = '''{% if request.GET.next %}<input type="hidden" name="next" value="{{ request.GET.next }}">{% elif request.POST.next %}<input type="hidden" name="next" value="{{ request.POST.next }}">{% endif %}'''

if broken in c:
    c = c.replace(broken, fixed, 1)
    print("[OK] customer/login.html: fixed next input")
elif "|default:request.POST.next|default: }}" in c:
    # Fallback: just remove the broken part
    import re
    c = re.sub(
        r'<input[^>]*name="next"[^>]*\|default:request\.POST\.next\|default:\s*"[^>]*>',
        fixed,
        c,
    )
    print("[OK] customer/login.html: fixed via regex")
else:
    print("[SKIP] broken pattern not found in login.html")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] customer/login.html saved")

# ═══ Fix signup/customer.html (just in case) ═══
p2 = Path("templates/core/signup/customer.html")
c2 = p2.read_text(encoding="utf-8")
orig2 = c2

if broken in c2:
    c2 = c2.replace(broken, fixed, 1)
    p2.write_text(c2, encoding="utf-8")
    print("[OK] signup/customer.html: fixed next input")
else:
    print("[SKIP] signup/customer.html already clean or no match")
