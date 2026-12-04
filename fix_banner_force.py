"""Force fix: banner + settings + view."""
from pathlib import Path
import re

print("=" * 60)
print("FIX: PWA Banner on Order Confirmation")
print("=" * 60)

# ─── 1. Fix view: default TRUE always ───
p = Path("core/views_customer.py")
c = p.read_text(encoding="utf-8")

old_view_pattern = re.compile(
    r'def order_confirmation\(request, order_id\):.*?return render\(request, "core/order_confirmation\.html",\s*\{[^}]*\}\)',
    re.DOTALL
)

new_view = '''def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    try:
        settings_obj = order.restaurant.settings
    except Exception:
        settings_obj = None
    return render(request, "core/order_confirmation.html", {
        "order": order,
        "promo_enabled": True,
        "promo_heading": getattr(settings_obj, "promo_heading", None) or "MORE ORDERS. MORE REWARDS!",
        "promo_message": getattr(settings_obj, "promo_message", None) or "Install our app today and enjoy exclusive rewards every time you visit us.",
    })'''

c2 = old_view_pattern.sub(new_view, c, count=1)
if c2 != c:
    p.write_text(c2, encoding="utf-8")
    print("[OK] View: promo_enabled=True always")
else:
    # Maybe pattern different - try looser
    print("[WARN] order_confirmation pattern not matched - check manually")
    idx = c.find("def order_confirmation")
    if idx > 0:
        print("Current function:")
        print(c[idx:idx+600])

# ─── 2. Fix template: ensure banner present ───
p2 = Path("templates/core/order_confirmation.html")
if not p2.exists():
    print(f"[ERR] {p2} haipo!")
else:
    t = p2.read_text(encoding="utf-8")
    
    if "pwaPromoBanner" in t:
        print("[SKIP] Banner already in template")
    else:
        banner = '''

<!-- PWA PROMO BANNER (forced by fix script) -->
<div id="pwaPromoBanner" class="max-w-3xl mx-auto px-4 mt-8 mb-8" style="display:block !important;">
    <div style="background: linear-gradient(135deg, #f97316 0%, #dc2626 100%); border-radius: 16px; padding: 24px; color: white; box-shadow: 0 10px 25px rgba(0,0,0,0.15); position: relative; overflow: hidden; font-family: system-ui, -apple-system, sans-serif;">
        
        <div style="display: inline-block; background: white; color: #ea580c; font-size: 11px; font-weight: 900; padding: 4px 12px; border-radius: 999px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px;">App Exclusive</div>
        
        <h2 style="margin: 0 0 8px 0; font-size: 26px; font-weight: 900; line-height: 1.2; color: white;">{{ promo_heading }}</h2>
        <p style="margin: 0 0 20px 0; font-size: 15px; color: #ffedd5; line-height: 1.5;">{{ promo_message }}</p>
        
        <div style="margin: 0 0 24px 0; font-size: 14px; color: #fed7aa;">
            <div style="margin: 6px 0;">🔔 Receive real-time order notifications.</div>
            <div style="margin: 6px 0;">🌟 Earn loyalty points with every eligible purchase.</div>
            <div style="margin: 6px 0;">🎁 Unlock exclusive rewards and discounts.</div>
            <div style="margin: 6px 0;">✨ Discover special restaurant offers.</div>
        </div>
        
        <div style="display: flex; flex-wrap: wrap; gap: 10px;">
            <button id="installAppBtn" onclick="triggerPWAInstall()" style="flex: 1; min-width: 200px; background: white; color: #ea580c; font-weight: 900; padding: 14px 20px; border: none; border-radius: 10px; cursor: pointer; font-size: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                📲 INSTALL OUR APP NOW
            </button>
            <button onclick="enableNotifications()" style="flex: 1; min-width: 200px; background: rgba(194, 65, 12, 0.6); color: white; font-weight: 700; padding: 14px 20px; border: 2px solid rgba(255, 255, 255, 0.4); border-radius: 10px; cursor: pointer; font-size: 15px;">
                🔔 Washa Notifications
            </button>
        </div>
        
        <p id="installInstructions" style="display: none; font-size: 12px; text-align: center; color: #fed7aa; margin-top: 12px; background: rgba(154, 52, 18, 0.5); padding: 10px; border-radius: 8px;">
            Bonyeza menyu ya browser (⋮) kisha uchague <strong>"Add to Home Screen"</strong> au <strong>"Install App"</strong>.
        </p>
    </div>
</div>

<script>
(function() {
    let deferredPrompt = null;
    window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); deferredPrompt = e; });
    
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
            if (inst) inst.style.display = 'block';
        }
    };
    
    window.enableNotifications = function() {
        if (!('Notification' in window)) { alert('Browser yako haiungi mkono notifications.'); return; }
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
<!-- END PWA PROMO BANNER -->
'''
        
        low = t.lower()
        if "</body>" in low:
            idx = low.rfind("</body>")
            t = t[:idx] + banner + t[idx:]
            p2.write_text(t, encoding="utf-8")
            print("[OK] Banner inserted kabla ya </body>")
        elif "</html>" in low:
            idx = low.rfind("</html>")
            t = t[:idx] + banner + t[idx:]
            p2.write_text(t, encoding="utf-8")
            print("[OK] Banner inserted kabla ya </html>")
        else:
            t = t + banner
            p2.write_text(t, encoding="utf-8")
            print("[OK] Banner appended mwishoni")
