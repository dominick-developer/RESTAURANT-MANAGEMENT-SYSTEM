from pathlib import Path

# ─── 1. signup/customer.html: ongeza `next` hidden input + pre-fill ───
p = Path("templates/core/signup/customer.html")
c = p.read_text(encoding="utf-8")

if 'name="next"' not in c:
    # Ongeza hidden input baada ya csrf_token
    if "{% csrf_token %}" in c:
        c = c.replace(
            "{% csrf_token %}",
            '{% csrf_token %}\n            <input type="hidden" name="next" value="{{ request.GET.next|default:request.POST.next|default:'' }}">',
            1,
        )
        print("[OK] next hidden input added to signup/customer.html")
    else:
        print("[WARN] csrf_token not found in signup/customer.html")

# Ongeza note kama kuna next param
if "Umekaribia kuweka oda yako" not in c and 'request.GET.next' in c:
    # Ongeza banner juu ya form
    anchor = '<div class="text-center mb-6">'
    if anchor in c:
        banner = '''{% if request.GET.next %}
        <div class="mb-4 p-3 rounded-xl bg-amber-50 border-2 border-amber-300 text-amber-900 text-sm">
            🛒 <strong>Umekaribia kuweka oda yako!</strong> Jisajili kwanza (dakika 1) ili kukamilisha oda.
        </div>
        {% endif %}
        
        '''
        c = c.replace(anchor, banner + anchor, 1)
        print("[OK] 'nearly checkout' banner added to signup/customer.html")

p.write_text(c, encoding="utf-8")

# ─── 2. customer/login.html: ongeza `next` hidden input ───
lp = Path("templates/core/customer/login.html")
lc = lp.read_text(encoding="utf-8")

if 'name="next"' not in lc:
    if "{% csrf_token %}" in lc:
        lc = lc.replace(
            "{% csrf_token %}",
            '{% csrf_token %}\n            <input type="hidden" name="next" value="{{ request.GET.next|default:request.POST.next|default:'' }}">',
            1,
        )
        lp.write_text(lc, encoding="utf-8")
        print("[OK] next hidden input added to customer/login.html")
else:
    print("[SKIP] customer/login.html already has next")

# ─── 3. Update customer_login view to handle `next` param ───
p = Path("core/views_customer_auth.py")
c = p.read_text(encoding="utf-8")

old = '''            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            messages.success(request, f"Karibu tena {acc.full_name}!")
            return redirect("customer_profile")'''

new = '''            login(request, acc, backend="core.auth_backends.MultiModelBackend")
            messages.success(request, f"Karibu tena {acc.full_name}!")
            
            next_url = request.GET.get("next") or request.POST.get("next", "")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("customer_profile")'''

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] customer_login: redirect to next URL")
else:
    print("[SKIP] customer_login already handles next")
