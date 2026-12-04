from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")

def save(name, content):
    p = Path(f"templates/core/customer_app/{name}")
    if p.exists():
        b = p.with_suffix(f".bak_{ts}.html")
        b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    p.write_text(content, encoding="utf-8")
    print(f"[OK] {name}")

def patch(name, old, new):
    p = Path(f"templates/core/customer_app/{name}")
    if not p.exists():
        print(f"[SKIP] {name} haipo")
        return
    c = p.read_text(encoding="utf-8")
    if old not in c:
        print(f"[WARN] {name}: pattern haipo")
        return
    b = p.with_suffix(f".bak_{ts}.html")
    b.write_text(c, encoding="utf-8")
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print(f"[OK] {name}: imebadilishwa")

# ═══════════════════════════════════════════════════════════════
# 1. NEW: my_location.html
# ═══════════════════════════════════════════════════════════════
save("my_location.html", '''{% load static %}<!DOCTYPE html>
<html lang="sw"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316"><title>Mahali Pangu — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; -webkit-tap-highlight-color: transparent; }
  #map { height: 300px; border-radius: 1rem; z-index: 0; }
  .leaflet-container { font-family: inherit; }
</style>
</head><body class="pb-10">

{% include "core/customer_app/partials/_sidebar.html" %}
<div class="main-wrapper min-h-screen">
  <div class="lg:hidden sticky top-0 z-30 bg-white/95 backdrop-blur-sm border-b border-gray-100 px-4 py-3 flex items-center gap-3">
    <button onclick="openMobileSidebar()" class="p-2 rounded-lg hover:bg-gray-100">
      <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/></svg>
    </button>
    <span class="font-black text-lg">MDS App</span>
  </div>

  <section class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 text-white px-5 lg:px-10 pt-8 lg:pt-14 pb-12 rounded-b-[2.5rem] lg:rounded-b-none shadow-xl">
    <div class="max-w-3xl">
      <a href="{% url 'customer_app:dashboard' %}" class="inline-flex items-center gap-2 bg-white/20 px-3 py-2 rounded-full mb-3 hover:bg-white/30">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg>
        <span class="text-sm font-bold">Nyumbani</span>
      </a>
      <h1 class="text-4xl lg:text-6xl font-black">📍 Mahali Pangu</h1>
      <p class="text-orange-100 text-lg lg:text-xl mt-2">Tuelezee unapoishi ili tuweze kukufikisha chakula</p>
    </div>
  </section>

  <main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-6 relative z-10 pb-8">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl bg-white shadow-md border-l-4 mb-4 {% if m.tags == 'error' %}border-red-500 text-red-800{% else %}border-green-500 text-green-800{% endif %} text-sm font-medium">{{ m }}</div>
    {% endfor %}{% endif %}

    <form method="POST" class="bg-white rounded-3xl shadow-lg p-6 lg:p-8 mb-5">
      {% csrf_token %}

      <h2 class="text-2xl font-black text-gray-900 mb-1">📌 Mahali Pako</h2>
      <p class="text-base text-gray-500 mb-5">Weka GPS au andika anwani yako</p>

      {% if preference.saved_address or preference.saved_latitude %}
      <div class="bg-green-50 border border-green-200 rounded-2xl p-4 mb-5">
        <p class="text-sm font-bold text-green-800 mb-1">✅ Mahali ulipohifadhi:</p>
        {% if preference.saved_address %}<p class="text-base text-green-900">{{ preference.saved_address }}</p>{% endif %}
        {% if preference.saved_latitude %}
        <p class="text-xs text-green-700 mt-1 font-mono">GPS: {{ preference.saved_latitude }}, {{ preference.saved_longitude }}</p>
        {% endif %}
      </div>
      {% endif %}

      <!-- GPS Button -->
      <div class="bg-blue-50 border border-blue-200 rounded-2xl p-4 mb-5">
        <p class="text-sm font-bold text-blue-900 mb-2">📍 GPS Automatically</p>
        <p class="text-xs text-blue-700 mb-3">Bonyeza kitufe ili kupata location yako kiotomatiki</p>
        <button type="button" id="gpsBtn" onclick="requestGPS()" class="bg-orange-500 hover:bg-orange-600 text-white font-bold px-5 py-3 rounded-xl text-sm">📍 Pata GPS Yangu</button>
        <p id="gpsStatus" class="text-sm text-gray-600 mt-2">Bado haijapatikana</p>
        <input type="hidden" name="lat" id="latInput" value="{% if preference.saved_latitude %}{{ preference.saved_latitude }}{% endif %}">
        <input type="hidden" name="lng" id="lngInput" value="{% if preference.saved_longitude %}{{ preference.saved_longitude }}{% endif %}">
      </div>

      <!-- Manual Address -->
      <label class="block text-base font-bold text-gray-700 mb-2">🏠 Au andika anwani yako manually</label>
      <textarea name="saved_address" rows="3" placeholder="Mfano: Tanzania, Arusha, Ngarenaro, Kituo cha Polisi" class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium mb-5">{{ preference.saved_address }}</textarea>

      <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white font-black py-4 rounded-xl text-lg shadow-lg transition">💾 Hifadhi Mahali</button>
    </form>

    {% if preference.saved_latitude and preference.saved_longitude %}
    <div class="bg-white rounded-3xl shadow-lg p-5">
      <h3 class="text-xl font-black text-gray-900 mb-3">🗺️ Mahali Pako Kwenye Ramani</h3>
      <div id="map"></div>
    </div>
    {% endif %}
  </main>
</div>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
function requestGPS() {
  if (!navigator.geolocation) { alert("Browser yako haiungi mkono GPS."); return; }
  document.getElementById("gpsStatus").textContent = "Inatafuta location...";
  document.getElementById("gpsBtn").disabled = true;
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = pos.coords.latitude, lng = pos.coords.longitude;
      document.getElementById("latInput").value = lat.toFixed(7);
      document.getElementById("lngInput").value = lng.toFixed(7);
      document.getElementById("gpsStatus").innerHTML = `✅ Imepatikana: <strong>${lat.toFixed(5)}, ${lng.toFixed(5)}</strong>`;
      document.getElementById("gpsStatus").className = "text-sm text-green-700 font-bold mt-2";
      document.getElementById("gpsBtn").disabled = false;
      document.getElementById("gpsBtn").className = "bg-green-500 text-white font-bold px-5 py-3 rounded-xl text-sm";
    },
    (err) => {
      document.getElementById("gpsStatus").textContent = "Imeshindwa: " + err.message;
      document.getElementById("gpsBtn").disabled = false;
      alert("Imeshindwa kupata GPS. Weka anwani manually.");
    },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }
  );
}

// Map preview kama GPS ipo
const savedLat = {% if preference.saved_latitude %}{{ preference.saved_latitude }}{% else %}null{% endif %};
const savedLng = {% if preference.saved_longitude %}{{ preference.saved_longitude }}{% else %}null{% endif %};
if (savedLat && savedLng && document.getElementById('map')) {
  const map = L.map('map').setView([savedLat, savedLng], 15);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap', maxZoom: 19 }).addTo(map);
  L.marker([savedLat, savedLng]).addTo(map).bindPopup('📍 Mahali Pako').openPopup();
}
</script>
</body></html>''')

# ═══════════════════════════════════════════════════════════════
# 2. Update order_now_choice.html — delivery description
# ═══════════════════════════════════════════════════════════════
patch("order_now_choice.html",
    '<p class="text-base text-gray-500 mt-2">Agiza chakula kikuletewe nyumbani</p>',
    '<p class="text-base text-gray-500 mt-2">Agiza chakula uletewe hadi ulipo</p>')

# ═══════════════════════════════════════════════════════════════
# 3. Update delivery_setup.html — subtitle
# ═══════════════════════════════════════════════════════════════
patch("delivery_setup.html",
    '<p class="text-orange-100 text-base lg:text-xl mt-2">Tuelekeze chakula kikufikie</p>',
    '<p class="text-orange-100 text-base lg:text-xl mt-2">Agiza chakula uletewe hadi ulipo</p>')

# ═══════════════════════════════════════════════════════════════
# 4. Update rewards.html — add explanation text
# ═══════════════════════════════════════════════════════════════
reward_explanation = '''<main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-8 relative z-10 pb-8">

    <div class="bg-gradient-to-br from-purple-50 via-indigo-50 to-blue-50 rounded-2xl shadow-sm p-5 lg:p-6 mb-5 border border-purple-100">
      <h2 class="text-xl lg:text-2xl font-black text-purple-900 mb-3">📖 Jinsi Points Zinavyofanya Kazi</h2>
      <div class="space-y-3">
        <div class="flex items-start gap-3">
          <span class="text-2xl flex-shrink-0">🛍️</span>
          <p class="text-base text-purple-900"><strong>Nunua chakula</strong> kwa kutumia platform yetu</p>
        </div>
        <div class="flex items-start gap-3">
          <span class="text-2xl flex-shrink-0">⭐</span>
          <p class="text-base text-purple-900">Unajipatia <strong class="text-orange-600">points 100 kila siku</strong> unaponunua chakula kwa kutumia app yetu</p>
        </div>
        <div class="flex items-start gap-3">
          <span class="text-2xl flex-shrink-0">⏳</span>
          <p class="text-base text-purple-900">Baada ya muda, <strong>vuna points zako</strong> na ununue chakula</p>
        </div>
        <div class="flex items-start gap-3">
          <span class="text-2xl flex-shrink-0">🎁</span>
          <p class="text-base text-purple-900"><strong>Points {{ min_pts }}</strong> = punguzo la <strong class="text-green-600">TZS {{ reward_val|floatformat:0 }}</strong></p>
        </div>
      </div>
    </div>'''

# Find the main opening in rewards.html
p = Path("templates/core/customer_app/rewards.html")
if p.exists():
    c = p.read_text(encoding="utf-8")
    old_main = '<main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-8 relative z-10 pb-8">'
    if "Jinsi Points Zinavyofanya Kazi" in c:
        print("[SKIP] rewards.html: explanation tayari ipo")
    elif old_main in c:
        b = p.with_suffix(f".bak_{ts}.html")
        b.write_text(c, encoding="utf-8")
        c = c.replace(old_main, reward_explanation, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] rewards.html: explanation text imeongezwa")
    else:
        print("[WARN] rewards.html: <main> haipo")

# ═══════════════════════════════════════════════════════════════
# 5. Update sidebar — My Location link → my_location view
# ═══════════════════════════════════════════════════════════════
patch("partials/_sidebar.html",
    '''<a href="{% url 'customer_app:dashboard' %}?gps=1#restaurants" class="nav-item">
      <span class="nav-icon">📍</span><span class="nav-label">My Location</span>
    </a>''',
    '''<a href="{% url 'customer_app:my_location' %}" class="nav-item">
      <span class="nav-icon">📍</span><span class="nav-label">My Location</span>
    </a>''')

print("\n[OK] Templates zote zimeandikwa")
