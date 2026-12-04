from pathlib import Path

# ═══ 1. Fix customer/login.html ═══
p = Path("templates/core/customer/login.html")
c = p.read_text(encoding="utf-8")
orig = c

# Badilisha "customer:customer_register" (namespace haipo) → /app/ (wizard)
old = '<a href="{% url \'customer:customer_register\' %}" class="text-orange-600 font-bold">Jisajili</a>'
new = '<a href="/app/" class="text-orange-600 font-bold">Jisajili</a>'

if old in c:
    c = c.replace(old, new, 1)
    print("[OK] customer/login.html: 'customer:customer_register' → /app/")
else:
    # Try other patterns
    import re
    c = re.sub(
        r"\{%\s*url\s+['\"]customer:customer_register['\"]\s*%\}",
        "/app/",
        c,
    )
    print("[OK] customer/login.html: fixed via regex")

# Ongeza note ya "Mteja mpya anajisajili hapa"
if "Mteja mpya?" not in c:
    # Badilisha mstari wa "Huna akaunti?"
    old_line = '<p class="text-center text-sm mt-6">Huna akaunti? <a href="/app/" class="text-orange-600 font-bold">Jisajili</a></p>'
    new_line = '''<p class="text-center text-sm mt-6">
        Huna akaunti? <a href="/app/" class="text-orange-600 font-bold">Jisajili hapa</a>
    </p>
    <p class="text-center text-xs text-gray-400 mt-2">
        Ni mfanyabiashara? <a href="/signup/" class="text-gray-600 underline">Chagua aina nyingine</a>
    </p>'''
    if old_line in c:
        c = c.replace(old_line, new_line, 1)

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] customer/login.html saved")

# ═══ 2. Fix signup/customer.html (kama ipo na ina shida hiyo hiyo) ═══
p2 = Path("templates/core/signup/customer.html")
if p2.exists():
    c2 = p2.read_text(encoding="utf-8")
    orig2 = c2
    
    # Badilisha customer:customer_login → /customer/login/
    c2 = c2.replace(
        "{% url 'customer:customer_login' %}",
        "/customer/login/"
    )
    c2 = c2.replace(
        '{% url "customer:customer_login" %}',
        "/customer/login/"
    )
    
    if c2 != orig2:
        p2.write_text(c2, encoding="utf-8")
        print("[OK] signup/customer.html saved")

# ═══ 3. Fix onboarding.html (kama ina customer_login) ═══
p3 = Path("templates/core/customer_app/onboarding.html")
if p3.exists():
    c3 = p3.read_text(encoding="utf-8")
    orig3 = c3
    
    c3 = c3.replace("{% url 'customer_login' %}", "/customer/login/")
    c3 = c3.replace('{% url "customer_login" %}', "/customer/login/")
    
    if c3 != orig3:
        p3.write_text(c3, encoding="utf-8")
        print("[OK] onboarding.html saved")
