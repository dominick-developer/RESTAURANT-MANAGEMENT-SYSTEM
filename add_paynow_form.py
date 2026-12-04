from pathlib import Path
p = Path("templates/core/order_confirmation.html")
c = p.read_text(encoding="utf-8")

if "pay_now" in c:
    print("[SKIP] Pay Now form tayari ipo")
    raise SystemExit(0)

# Tafuta mahali pa kuweka fomu (chini ya order summary, kabla ya PWA banner)
# Tutatumia alama ya "<!-- ═══ PWA PROMO BANNER" kama anchor
anchor = "<!-- ═══ PWA PROMO BANNER"

paynow_form = '''
<!-- ═══ PAY NOW (AzamPay) ═══ -->
{% if order.payment_status == "PENDING" %}
<div class="bg-white rounded-2xl shadow-lg p-6 mb-6">
    <h3 class="text-xl font-extrabold text-gray-900 mb-2">💳 Lipa Sasa (Pay Now)</h3>
    <p class="text-sm text-gray-600 mb-4">Ingiza namba yako ya simu ili upokee prompt ya malipo.</p>
    
    <form method="POST" action="{% url 'pay_now' order.id %}" class="space-y-3">
        {% csrf_token %}
        <div>
            <label class="block text-sm font-bold mb-1">Namba ya Simu</label>
            <input type="tel" name="phone" required placeholder="0712345678" class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
        </div>
        <div>
            <label class="block text-sm font-bold mb-1">Mtandao</label>
            <select name="provider" class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
                <option value="Mpesa">M-Pesa</option>
                <option value="Airtel">Airtel Money</option>
                <option value="Tigo">Mix by Yas (Tigo)</option>
                <option value="Halopesa">HaloPesa</option>
                <option value="Azampesa">AzamPesa</option>
            </select>
        </div>
        <button type="submit" class="w-full bg-orange-500 text-white font-extrabold py-3.5 rounded-xl hover:bg-orange-600 transition shadow-lg">
            📲 Tuma Ombi la Malipo
        </button>
    </form>
</div>
{% endif %}
'''

if anchor in c:
    c = c.replace(anchor, paynow_form + "\n" + anchor, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] Pay Now form imeongezwa kwenye order_confirmation.html")
else:
    print("[WARN] Anchor haipo - ongeza fomu mwenyewe kwenye template")
