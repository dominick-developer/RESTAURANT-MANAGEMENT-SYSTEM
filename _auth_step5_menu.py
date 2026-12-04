from pathlib import Path

p = Path("templates/core/customer_app/preorder_menu.html")
c = p.read_text(encoding="utf-8")

if "menu_auth_prompt" in c:
    print("[SKIP] Menu auth prompt already exists")
    raise SystemExit(0)

# Ongeza banner nyuma ya header (juu ya categories)
anchor = "<main class=\"max-w-2xl mx-auto p-4 space-y-4\">"

if anchor in c:
    banner = '''<main class="max-w-2xl mx-auto p-4 space-y-4">

    {% if not user.is_authenticated or user.employee %}
    <div id="menu_auth_prompt" class="bg-gradient-to-r from-blue-50 to-indigo-50 border-2 border-blue-200 rounded-2xl p-4 mb-2">
        <div class="flex items-start gap-3">
            <span class="text-2xl">💡</span>
            <div class="flex-1">
                <p class="text-sm text-gray-700 font-medium">
                    Unaweza kuagiza bila akaunti. Lakini ukiwa na akaunti, utaweza kufuatilia oda zako na kupata points.
                </p>
                <div class="flex gap-2 mt-2">
                    <a href="{% url 'customer_login' %}?next={% url 'customer_app:preorder_menu' restaurant_id=restaurant.id %}" 
                       class="text-xs font-bold text-blue-600 hover:underline">Ingia</a>
                    <span class="text-xs text-gray-400">·</span>
                    <a href="{% url 'customer_register' %}?next={% url 'customer_app:preorder_menu' restaurant_id=restaurant.id %}" 
                       class="text-xs font-bold text-blue-600 hover:underline">Jisajili</a>
                </div>
            </div>
        </div>
    </div>
    {% endif %}
'''
    
    c = c.replace(anchor, banner, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] Auth prompt added to preorder_menu.html")
else:
    print("[WARN] Main tag not matched")
