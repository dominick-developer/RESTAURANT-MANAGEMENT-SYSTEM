from pathlib import Path
from datetime import datetime

p = Path("templates/core/customer_app/dashboard.html")

if p.exists():
    backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[OK] Backup: {backup.name}")

c = p.read_text(encoding="utf-8")

# ═══════════════════════════════════════════════════════════════
# FIX 1: Featured cards kubwa (2-col desktop, h-56 images)
# ═══════════════════════════════════════════════════════════════
old_featured = '''<div class="flex gap-3 overflow-x-auto hide-scrollbar pb-2 -mx-4 px-4
                            lg:grid lg:grid-cols-4 lg:gap-4 lg:overflow-visible lg:mx-0 lg:px-0 lg:pb-0">
                    {% for item in featured_items %}
                    <a href="{% url 'customer_app:preorder_menu' restaurant_id=item.restaurant.id %}" class="card-press card-hover min-w-[160px] w-40 lg:w-auto lg:min-w-0 bg-white rounded-2xl shadow-md overflow-hidden flex-shrink-0 lg:flex-shrink">
                        <div class="h-32 bg-gray-100 relative">
                            {% if item.image %}
                            <img src="{{ item.image.url }}" class="w-full h-full object-cover" alt="{{ item.name_en }}">
                            {% else %}
                            <div class="w-full h-full flex items-center justify-center text-4xl bg-gradient-to-br from-orange-50 to-red-50">🍲</div>
                            {% endif %}
                            <div class="absolute top-2 right-2 bg-white/95 backdrop-blur-sm px-2 py-0.5 rounded-full">
                                <span class="text-xs font-black text-green-600">TZS {{ item.price|floatformat:0 }}</span>
                            </div>
                        </div>
                        <div class="p-2.5">
                            <p class="font-bold text-sm text-gray-900 truncate">{{ item.name_en }}</p>
                            <p class="text-[10px] text-gray-500 truncate">{{ item.restaurant.name }}</p>
                        </div>
                    </a>
                    {% endfor %}
                </div>'''

new_featured = '''<div class="flex gap-3 overflow-x-auto hide-scrollbar pb-2 -mx-4 px-4
                            lg:grid lg:grid-cols-2 lg:gap-5 lg:overflow-visible lg:mx-0 lg:px-0 lg:pb-0">
                    {% for item in featured_items %}
                    <a href="{% url 'customer_app:preorder_menu' restaurant_id=item.restaurant.id %}" class="card-press card-hover min-w-[240px] w-64 lg:w-auto lg:min-w-0 bg-white rounded-2xl shadow-md overflow-hidden flex-shrink-0 lg:flex-shrink">
                        <div class="h-44 lg:h-56 bg-gray-100 relative">
                            {% if item.image %}
                            <img src="{{ item.image.url }}" class="w-full h-full object-cover" alt="{{ item.name_en }}">
                            {% else %}
                            <div class="w-full h-full flex items-center justify-center text-6xl bg-gradient-to-br from-orange-50 to-red-50">🍲</div>
                            {% endif %}
                            <div class="absolute top-3 right-3 bg-white/95 backdrop-blur-sm px-3 py-1 rounded-full shadow-md">
                                <span class="text-sm font-black text-green-600">TZS {{ item.price|floatformat:0 }}</span>
                            </div>
                        </div>
                        <div class="p-3 lg:p-4">
                            <p class="font-extrabold text-base lg:text-lg text-gray-900 truncate">{{ item.name_en }}</p>
                            <p class="text-xs lg:text-sm text-gray-500 truncate mt-1">{{ item.restaurant.name }}</p>
                        </div>
                    </a>
                    {% endfor %}
                </div>'''

if old_featured in c:
    c = c.replace(old_featured, new_featured, 1)
    print("[OK] Featured cards zimekuzwa (2-col desktop, h-56 images)")
else:
    print("[WARN] Featured block not found — angalia template manually")

# ═══════════════════════════════════════════════════════════════
# FIX 2: Ongeza GPS JS + nearby section
# ═══════════════════════════════════════════════════════════════

# Weka GPS indicator karibu na "Migahawa" heading
old_restaurants = '''<div id="restaurants">
                <div class="flex items-center justify-between mb-3">
                    <h2 class="text-lg lg:text-xl font-extrabold text-gray-900">🏪 Migahawa</h2>
                    <a href="{% url 'customer_app:explore' %}" class="text-xs lg:text-sm text-orange-600 font-bold hover:underline">Zote →</a>
                </div>'''

new_restaurants = '''<div id="restaurants">
                <div class="flex items-center justify-between mb-3">
                    <h2 class="text-lg lg:text-xl font-extrabold text-gray-900">🏪 Migahawa</h2>
                    <div class="flex items-center gap-2">
                        <button id="gpsBtn" onclick="requestGPS()" class="text-xs lg:text-sm bg-orange-100 text-orange-700 font-bold px-3 py-1.5 rounded-full hover:bg-orange-200 transition flex items-center gap-1">
                            📍 <span id="gpsStatus">Weka location</span>
                        </button>
                        <a href="{% url 'customer_app:explore' %}" class="text-xs lg:text-sm text-orange-600 font-bold hover:underline">Zote →</a>
                    </div>
                </div>
                <div id="gpsBanner" class="hidden mb-3 p-3 rounded-xl bg-green-50 border border-green-200 text-sm text-green-800">
                    ✅ Tuko karibu nawe! Tunaonyesha migahawa iliyo karibu.
                </div>'''

if old_restaurants in c:
    c = c.replace(old_restaurants, new_restaurants, 1)
    print("[OK] GPS button + banner imeongezwa")

# Ongeza data-distance attribute kwa restaurant cards
old_rest_card = '''<a href="{% url 'customer_app:preorder_menu' restaurant_id=r.id %}" class="card-press card-hover flex items-center gap-3 bg-white rounded-2xl shadow-sm p-3 hover:shadow-md transition">
                        <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-orange-100 to-red-100 flex items-center justify-center text-2xl flex-shrink-0">🍽️</div>
                        <div class="flex-1 min-w-0">
                            <p class="font-bold text-gray-900 truncate">{{ r.name }}</p>
                            <p class="text-xs text-gray-500 truncate">{{ r.region }} • {{ r.get_category_display }}</p>
                        </div>
                        <span class="text-orange-500 font-bold">→</span>
                    </a>'''

new_rest_card = '''<a href="{% url 'customer_app:preorder_menu' restaurant_id=r.id %}" 
                       data-restaurant-id="{{ r.id }}"
                       class="restaurant-card card-press card-hover flex items-center gap-3 bg-white rounded-2xl shadow-sm p-3 hover:shadow-md transition">
                        <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-orange-100 to-red-100 flex items-center justify-center text-2xl flex-shrink-0">🍽️</div>
                        <div class="flex-1 min-w-0">
                            <p class="font-bold text-gray-900 truncate">{{ r.name }}</p>
                            <p class="text-xs text-gray-500 truncate">{{ r.region }} • {{ r.get_category_display }}</p>
                            <p class="distance-badge text-xs font-bold text-orange-600 mt-0.5 hidden"></p>
                        </div>
                        <span class="text-orange-500 font-bold">→</span>
                    </a>'''

if old_rest_card in c:
    c = c.replace(old_rest_card, new_rest_card, 1)
    print("[OK] Restaurant cards: data attributes + distance badge")

# Ongeza JS kwenye mwisho (kabla ya </body>)
gps_js = '''
<script>
// ═══════════════════════════════════════════════════════════════
// GPS + GEO-DELIVERY
// ═══════════════════════════════════════════════════════════════
const RESTAURANTS_GEO = {{ restaurants_geo|safe }};
let userLocation = null;

// Haversine formula — umbali kati ya pointi 2 (km)
function haversine(lat1, lon1, lat2, lon2) {
    const R = 6371;
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
              Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
              Math.sin(dLon/2) * Math.sin(dLon/2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return R * c;
}

// Omba ruhusa ya GPS
function requestGPS() {
    const btn = document.getElementById("gpsBtn");
    const status = document.getElementById("gpsStatus");
    
    if (!navigator.geolocation) {
        alert("Browser yako haiungi mkono GPS.");
        return;
    }

    status.textContent = "Inatafuta...";
    btn.disabled = true;

    navigator.geolocation.getCurrentPosition(
        (pos) => {
            userLocation = { lat: pos.coords.latitude, lng: pos.coords.longitude };
            status.textContent = "Imepatikana ✓";
            btn.classList.remove("bg-orange-100", "text-orange-700");
            btn.classList.add("bg-green-100", "text-green-700");
            document.getElementById("gpsBanner").classList.remove("hidden");
            updateDistances();
        },
        (err) => {
            status.textContent = "Imeshindwa";
            btn.disabled = false;
            let msg = "Imeshindwa kupata location yako.";
            if (err.code === 1) msg = "Umezuia location. Fungua settings za browser.";
            alert(msg);
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }
    );
}

// Sasisha umbali kwa kila restaurant card
function updateDistances() {
    if (!userLocation) return;

    document.querySelectorAll(".restaurant-card").forEach(card => {
        const id = card.dataset.restaurantId;
        const rest = RESTAURANTS_GEO.find(r => r.id === id);
        if (!rest || !rest.lat || !rest.lng) return;

        const dist = haversine(userLocation.lat, userLocation.lng, rest.lat, rest.lng);
        const badge = card.querySelector(".distance-badge");
        if (!badge) return;

        badge.classList.remove("hidden");

        // Nje ya delivery radius?
        const inRadius = rest.delivery_enabled && dist <= rest.radius_km;

        if (rest.delivery_enabled) {
            if (inRadius) {
                const fee = rest.delivery_fee > 0 ? `TZS ${rest.delivery_fee.toLocaleString()}` : "BURE";
                badge.innerHTML = `📍 ${dist.toFixed(1)} km · 🛵 ${fee}`;
                badge.className = "distance-badge text-xs font-bold text-green-600 mt-0.5";
            } else {
                badge.innerHTML = `📍 ${dist.toFixed(1)} km · ❌ Nje ya delivery area`;
                badge.className = "distance-badge text-xs font-bold text-red-500 mt-0.5";
                card.style.opacity = "0.65";
            }
        } else {
            badge.innerHTML = `📍 ${dist.toFixed(1)} km`;
            badge.className = "distance-badge text-xs font-bold text-gray-500 mt-0.5";
        }
    });

    // Panga upya: walio karibu kwanza
    const container = document.querySelector("#restaurants .space-y-2");
    if (container) {
        const cards = Array.from(container.querySelectorAll(".restaurant-card"));
        cards.sort((a, b) => {
            const ra = RESTAURANTS_GEO.find(r => r.id === a.dataset.restaurantId) || {};
            const rb = RESTAURANTS_GEO.find(r => r.id === b.dataset.restaurantId) || {};
            const da = (ra.lat && ra.lng && userLocation) ? haversine(userLocation.lat, userLocation.lng, ra.lat, ra.lng) : 9999;
            const db = (rb.lat && rb.lng && userLocation) ? haversine(userLocation.lat, userLocation.lng, rb.lat, rb.lng) : 9999;
            return da - db;
        });
        cards.forEach(card => container.appendChild(card));
    }
}

// Ongeza map link kwenye restaurant menu view (navigation)
console.log("🌍 GPS ready. Bonyeza 'Weka location' kuona umbali.");
</script>
'''

if "</body>" in c and "RESTAURANTS_GEO" not in c:
    idx = c.rfind("</body>")
    c = c[:idx] + gps_js + "\n" + c[idx:]
    print("[OK] GPS JavaScript imeongezwa")

p.write_text(c, encoding="utf-8")
print("[OK] Template imehifadhiwa")
