from pathlib import Path

p = Path("templates/core/customer_app/order_success.html")
c = p.read_text(encoding="utf-8")
orig = c

# Badilisha block ya "Fuatilia Oda"
old_block = '''        <a href="{% url 'order_track' session_token=order.session.id %}" 
           class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3.5 rounded-xl shadow">
            👁️ Fuatilia Oda
        </a>'''

new_block = '''        {% if order.session %}
        <a href="{% url 'order_track' session_token=order.session.id %}" 
           class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3.5 rounded-xl shadow">
            👁️ Fuatilia Oda
        </a>
        {% else %}
        <a href="{% url 'customer_app:dashboard' %}" 
           class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3.5 rounded-xl shadow">
            📋 Oda Zangu
        </a>
        {% endif %}'''

if old_block in c:
    c = c.replace(old_block, new_block, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] order_success.html: 'Fuatilia' inaonekana tu kama session ipo")
elif "order.session" in c and "{% if order.session %}" not in c:
    # Fallback: regex replacement
    import re
    c = re.sub(
        r"<a href=\"\{% url 'order_track'[^>]*>.*?</a>",
        '''{% if order.session %}<a href="{% url 'order_track' session_token=order.session.id %}" class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3.5 rounded-xl shadow">👁️ Fuatilia Oda</a>{% else %}<a href="{% url 'customer_app:dashboard' %}" class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3.5 rounded-xl shadow">📋 Oda Zangu</a>{% endif %}''',
        c,
        count=1,
        flags=re.DOTALL,
    )
    p.write_text(c, encoding="utf-8")
    print("[OK] order_success.html: fixed via regex")
else:
    print("[WARN] Pattern not matched — angalia template manually")
