from pathlib import Path

p = Path("templates/core/customer_app/onboarding.html")
c = p.read_text(encoding="utf-8")

# Kama logged-in customer, ficha fields za name+phone (zipo kwenye account)
# Na ongeza note juu

if "onboarding_logged_in_notice" in c:
    print("[SKIP] Already updated")
    raise SystemExit(0)

# Ongeza notice juu ya form
anchor = '<form method="POST" action="{% url \'customer_app:save_onboarding\' %}" class="space-y-4">'

if anchor in c:
    notice = '''{% if user.is_authenticated and user.username %}
    <div id="onboarding_logged_in_notice" class="mb-4 p-3 rounded-xl bg-blue-50 border border-blue-200 text-blue-900 text-sm">
        ✅ Umefanya signup! Taarifa zako zimejazwa. Chagua muda wa kula tu.
    </div>
    {% endif %}

    '''
    c = c.replace(anchor, notice + anchor, 1)

# Ficha fields za jina + simu kama logged in
old_name_field = '''        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Jina Lako *</label>
            <input type="text" name="full_name" required autofocus
                   placeholder="Mfano: Juma Ali"
                   class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
        </div>'''

new_name_field = '''        {% if user.is_authenticated and user.full_name %}
        <input type="hidden" name="full_name" value="{{ user.full_name }}">
        {% else %}
        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Jina Lako *</label>
            <input type="text" name="full_name" required autofocus
                   placeholder="Mfano: Juma Ali"
                   class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
        </div>
        {% endif %}'''

if old_name_field in c:
    c = c.replace(old_name_field, new_name_field, 1)
    print("[OK] full_name field hidden if logged in")

old_phone_field = '''        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Namba ya Simu (hiari)</label>
            <input type="tel" name="phone" placeholder="0712345678"
                   class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            <p class="text-xs text-gray-400 mt-1">Tutatumia kukutumia taarifa za oda</p>
        </div>'''

new_phone_field = '''        {% if user.is_authenticated and user.phone %}
        <input type="hidden" name="phone" value="{{ user.phone }}">
        {% else %}
        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Namba ya Simu (hiari)</label>
            <input type="tel" name="phone" placeholder="0712345678"
                   class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            <p class="text-xs text-gray-400 mt-1">Tutatumia kukutumia taarifa za oda</p>
        </div>
        {% endif %}'''

if old_phone_field in c:
    c = c.replace(old_phone_field, new_phone_field, 1)
    print("[OK] phone field hidden if logged in")

p.write_text(c, encoding="utf-8")
print("[OK] onboarding.html saved")
