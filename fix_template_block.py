from pathlib import Path
from datetime import datetime

p = Path("templates/core/order_confirmation.html")

# Backup
if p.exists():
    backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[OK] Backup: {backup.name}")

template = '''{% extends "base.html" %}
{% block title %}Oda Imepokelewa{% endblock %}
{% block body %}
<div class="max-w-md mx-auto bg-white min-h-screen shadow-lg flex flex-col items-center p-6">

    <!-- SUCCESS -->
    <div class="w-24 h-24 rounded-full bg-green-100 flex items-center justify-center text-5xl mb-6 mt-8">✅</div>
    <h1 class="text-2xl font-extrabold text-navy mb-2">Oda Imepokelewa!</h1>
    <p class="text-gray-600 mb-6">Asante! Oda yako imetumwa jikoni.</p>

    <!-- ORDER SUMMARY -->
    <div class="bg-gray-50 rounded-2xl p-6 w-full mb-6 text-left">
        <p class="text-xs text-gray-500 uppercase font-semibold">Namba ya Oda</p>
        <p class="font-mono font-extrabold text-xl mb-4 text-navy">{{ order.order_number }}</p>
        <p class="text-xs text-gray-500 uppercase font-semibold">Meza</p>
        <p class="font-semibold text-base mb-4">{{ order.table.label }}</p>
        <p class="text-xs text-gray-500 uppercase font-semibold">Jumla</p>
        <p class="font-extrabold text-orange-500 text-2xl">TZS {{ order.total_amount|floatformat:0 }}</p>
    </div>

    <!-- ACTION BUTTONS -->
    <div class="w-full space-y-3 mb-6">
        {% if customer_session %}
        <a href="{% url 'order_track' session_token=customer_session.token %}"
           class="block w-full bg-orange-500 hover:bg-orange-600 text-white py-3.5 rounded-xl font-bold text-lg shadow-lg text-center">
            👁️ Fuatilia Oda Yako
        </a>
        {% endif %}
        <a href="{% url 'order_receipt' order.id %}" target="_blank"
           class="block w-full bg-gray-200 hover:bg-gray-300 text-gray-800 py-3 rounded-xl font-semibold text-center">
            🧾 Angalia Risiti
        </a>
    </div>

    <p class="text-xs text-gray-500 mb-6 text-center">
        {% if order.payment_status == "PENDING" %}
        💰 Malipo yatasubiri — lipa kwa mhudumu/cashier.
        {% else %}
        ✅ Malipo yamekamilika.
        {% endif %}
    </p>

    <!-- PWA PROMO BANNER (INSIDE block body — itaonekana sasa) -->
    {% if promo_enabled %}
    <div id="pwaPromoBanner" class="w-full mb-6">
        <div class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 rounded-2xl shadow-xl p-6 text-white relative overflow-hidden">
            <div class="absolute -top-12 -right-12 w-40 h-40 bg-white opacity-10 rounded-full"></div>
            <div class="absolute -bottom-16 -left-16 w-36 h-36 bg-white opacity-10 rounded-full"></div>

            <div class="relative z-10">
                <div class="inline-block bg-white text-orange-600 text-xs font-black px-3 py-1 rounded-full uppercase tracking-wider shadow-sm mb-3">
                    App Exclusive
                </div>
                <h2 class="text-2xl font-black mb-2 leading-tight">{{ promo_heading }}</h2>
                <p class="text-orange-50 text-sm mb-4">{{ promo_message }}</p>

                <div class="space-y-1.5 mb-5 text-sm font-medium text-orange-100">
                    <div class="flex items-center gap-2"><span>🔔</span> Receive real-time order notifications.</div>
                    <div class="flex items-center gap-2"><span>🌟</span> Earn loyalty points with every eligible purchase.</div>
                    <div class="flex items-center gap-2"><span>🎁</span> Unlock exclusive rewards and discounts.</div>
                    <div class="flex items-center gap-2"><span>✨</span> Discover special restaurant offers.</div>
                </div>

                <div class="flex flex-col gap-3">
                    <button onclick="triggerPWAInstall()" class="w-full bg-white text-orange-600 font-extrabold py-3 px-4 rounded-xl shadow-lg hover:bg-orange-50 transition flex justify-center items-center gap-2">
                        📲 INSTALL OUR APP NOW
                    </button>
                    <button onclick="enableNotifications()" class="w-full bg-orange-700 bg-opacity-60 border-2 border-orange-300 text-white font-bold py-3 px-4 rounded-xl hover:bg-orange-700 transition flex justify-center items-center gap-2">
                        🔔 Washa Notifications
                    </button>
                </div>

                <p id="installInstructions" class="hidden text-xs text-center text-orange-100 mt-3 bg-orange-800 bg-opacity-40 rounded-lg p-2">
                    Bonyeza menyu ya browser (⋮) kisha uchague <strong>"Add to Home Screen"</strong> au <strong>"Install App"</strong>.
                </p>
            </div>
        </div>
    </div>
    {% endif %}

</div>

{% if promo_enabled %}
<script>
(function() {
    let deferredPrompt = null;

    window.addEventListener('beforeinstallprompt', (e) => {
        e.preventDefault();
        deferredPrompt = e;
    });

    window.triggerPWAInstall = function() {
        if (deferredPrompt) {
            deferredPrompt.prompt();
            deferredPrompt.userChoice.then((r) => {
                if (r.outcome === 'accepted') {
                    const b = document.getElementById('pwaPromoBanner');
                    if (b) b.style.display = 'none';
                    localStorage.setItem('pwa_installed', 'true');
                }
                deferredPrompt = null;
            });
        } else {
            const inst = document.getElementById('installInstructions');
            if (inst) inst.classList.remove('hidden');
        }
    };

    window.enableNotifications = function() {
        if (!('Notification' in window)) {
            alert('Browser yako haiungi mkono notifications.');
            return;
        }
        Notification.requestPermission().then((p) => {
            if (p === 'granted') alert('Asante! Sasa utapokea taarifa za oda yako.');
            else alert('Umezuia notifications. Unaweza kuwasha kwenye settings za browser.');
        });
    };

    if (window.matchMedia('(display-mode: standalone)').matches || localStorage.getItem('pwa_installed') === 'true') {
        const b = document.getElementById('pwaPromoBanner');
        if (b) b.style.display = 'none';
    }
})();
</script>
{% endif %}
{% endblock %}
'''

p.write_text(template, encoding="utf-8")
print("[OK] order_confirmation.html imeandikwa upya: banner INSIDE block body + Track Order button ipo")
