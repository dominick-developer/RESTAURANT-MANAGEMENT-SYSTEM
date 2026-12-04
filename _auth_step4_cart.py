from pathlib import Path

p = Path("templates/core/customer_app/preorder_cart.html")
c = p.read_text(encoding="utf-8")

if "checkout_auth_banner" in c:
    print("[SKIP] Auth banner already in cart")
    raise SystemExit(0)

# Ongeza banner juu ya checkout form (kama hajalogin)
anchor = '<form method="POST" action="{% url \'customer_app:preorder_checkout\' restaurant_id=restaurant.id %}" class="bg-white rounded-2xl shadow-md p-4 space-y-4">'

if anchor in c:
    banner = '''{% if not is_logged_in %}
    <div id="checkout_auth_banner" class="bg-gradient-to-r from-amber-50 to-orange-50 border-2 border-amber-300 rounded-2xl p-5 mb-4">
        <div class="flex items-start gap-3">
            <span class="text-3xl">🔐</span>
            <div class="flex-1">
                <h3 class="font-black text-gray-900 mb-1">Jisajili / Ingia kuendelea</h3>
                <p class="text-sm text-gray-600 mb-3">Ili kuweka oda yako, unahitaji akaunti. Dakika 1 tu!</p>
                <div class="flex flex-col sm:flex-row gap-2">
                    <a href="{% url 'customer_register' %}?next={% url 'customer_app:preorder_cart' restaurant_id=restaurant.id %}"
                       class="flex-1 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white font-bold py-2.5 rounded-xl text-center text-sm shadow transition">
                        📝 Jisajili Mpya
                    </a>
                    <a href="{% url 'customer_login' %}?next={% url 'customer_app:preorder_cart' restaurant_id=restaurant.id %}"
                       class="flex-1 bg-white border-2 border-orange-500 text-orange-600 font-bold py-2.5 rounded-xl text-center text-sm hover:bg-orange-50 transition">
                        🔑 Nina Akaunti (Ingia)
                    </a>
                </div>
            </div>
        </div>
    </div>
    {% endif %}

    '''
    c = c.replace(anchor, banner + anchor, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] Auth banner added to preorder_cart.html")
else:
    print("[WARN] Cart form not found - angeza banner manually")
