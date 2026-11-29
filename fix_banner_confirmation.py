from pathlib import Path
p = Path("templates/core/order_confirmation.html")
c = p.read_text(encoding="utf-8")

if "pwaPromoBanner" in c:
    print("[SKIP] Banner already present")
else:
    banner = '''

<!-- PWA PROMO BANNER (Auto-injected) -->
{% if promo_enabled %}
<script src="https://cdn.tailwindcss.com"></script>
<div id="pwaPromoBanner" class="max-w-3xl mx-auto px-4 mt-8 mb-8">
    <div class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 rounded-2xl shadow-xl p-6 md:p-8 text-white relative overflow-hidden">
        <div class="absolute -top-12 -right-12 w-48 h-48 bg-white opacity-10 rounded-full"></div>
        <div class="absolute -bottom-16 -left-16 w-40 h-40 bg-white opacity-10 rounded-full"></div>
        
        <div class="relative z-10">
            <div class="flex items-center gap-2 mb-3">
                <span class="bg-white text-orange-600 text-xs font-black px-3 py-1 rounded-full uppercase tracking-wider shadow-sm">App Exclusive</span>
            </div>
            <h2 class="text-2xl md:text-3xl font-black mb-2 leading-tight">{{ promo_heading }}</h2>
            <p class="text-orange-50 text-sm md:text-base mb-4">{{ promo_message }}</p>
            
            <ul class="space-y-1.5 mb-6 text-sm font-medium text-orange-100">
                <li class="flex items-center gap-2"><span>🔔</span> Receive real-time order notifications.</li>
                <li class="flex items-center gap-2"><span>🌟</span> Earn loyalty points with every eligible purchase.</li>
                <li class="flex items-center gap-2"><span>🎁</span> Unlock exclusive rewards and discounts.</li>
                <li class="flex items-center gap-2"><span>✨</span> Discover special restaurant offers.</li>
            </ul>
            
            <div class="flex flex-col sm:flex-row gap-3">
                <button id="installAppBtn" onclick="triggerPWAInstall()" class="flex-1 bg-white text-orange-600 font-extrabold py-3 px-4 rounded-xl shadow-lg hover:bg-orange-50 transition flex justify-center items-center gap-2">
                    📲 INSTALL OUR APP NOW
                </button>
                <button onclick="enableNotifications()" class="flex-1 bg-orange-700 bg-opacity-60 border-2 border-orange-300 text-white font-bold py-3 px-4 rounded-xl hover:bg-orange-700 transition flex justify-center items-center gap-2">
                    🔔 Washa Notifications
                </button>
            </div>
            
            <p id="installInstructions" class="hidden text-xs text-center text-orange-100 mt-3 bg-orange-800 bg-opacity-40 rounded-lg p-2">
                Bonyeza menyu ya browser (⋮) kisha uchague <strong>"Add to Home Screen"</strong> au <strong>"Install App"</strong>.
            </p>
        </div>
    </div>
</div>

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
            deferredPrompt.userChoice.then((result) => {
                if (result.outcome === 'accepted') {
                    const b = document.getElementById('pwaPromoBanner');
                    if (b) b.style.display = 'none';
                    localStorage.setItem('pwa_installed', 'true');
                }
                deferredPrompt = null;
            });
        } else {
            document.getElementById('installInstructions').classList.remove('hidden');
        }
    };
    
    window.enableNotifications = function() {
        if (!('Notification' in window)) {
            alert('Browser yako haiungi mkono notifications.');
            return;
        }
        Notification.requestPermission().then((perm) => {
            if (perm === 'granted') {
                alert('Asante! Sasa utapokea taarifa za oda yako.');
            } else {
                alert('Umezuia notifications. Unaweza kuwasha kwenye settings za browser.');
            }
        });
    };
    
    if (window.matchMedia('(display-mode: standalone)').matches || localStorage.getItem('pwa_installed') === 'true') {
        const b = document.getElementById('pwaPromoBanner');
        if (b) b.style.display = 'none';
    }
})();
</script>
{% endif %}
<!-- END PWA PROMO BANNER -->
'''

    low = c.lower()
    if "</body>" in low:
        idx = low.rfind("</body>")
        c = c[:idx] + banner + c[idx:]
        p.write_text(c, encoding="utf-8")
        print("[OK] Banner imewekwa kabla ya </body>")
    elif "</html>" in low:
        idx = low.rfind("</html>")
        c = c[:idx] + banner + c[idx:]
        p.write_text(c, encoding="utf-8")
        print("[OK] Banner imewekwa kabla ya </html>")
    else:
        c = c + banner
        p.write_text(c, encoding="utf-8")
        print("[OK] Banner imewekwa mwishoni mwa file")
