from pathlib import Path

p = Path("templates/core/restaurant_admin/delivery_settings.html")
p.parent.mkdir(parents=True, exist_ok=True)

template = """{% load static %}<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Delivery Settings — {{ restaurant.name }}</title>
<script src="https://cdn.tailwindcss.com"></script>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  body { font-family: system-ui, -apple-system, sans-serif; background: #f9fafb; }
  #map { height: 420px; border-radius: 1rem; z-index: 0; }
  .leaflet-container { font-family: inherit; }
</style>
</head>
<body class="pb-10">

<header class="bg-gradient-to-r from-orange-500 to-red-600 text-white px-5 py-4 shadow-lg">
  <div class="max-w-4xl mx-auto flex items-center justify-between">
    <div class="min-w-0">
      <p class="text-orange-100 text-xs font-bold uppercase tracking-wider">Mipangilio ya Delivery</p>
      <h1 class="text-xl font-black truncate">{{ restaurant.name }}</h1>
    </div>
    <a href="{% url 'customer_app:dashboard' %}"
       class="bg-white/20 px-3 py-2 rounded-lg text-sm font-bold hover:bg-white/30 transition whitespace-nowrap ml-3">
      ← Rudi
    </a>
  </div>
</header>

<main class="max-w-4xl mx-auto px-4 py-6 space-y-5">

  {% if messages %}{% for m in messages %}
  <div class="p-3 rounded-xl border-l-4 text-sm font-medium
              {% if m.tags == 'error' %}border-red-500 bg-red-50 text-red-800{% else %}border-green-500 bg-green-50 text-green-800{% endif %}">
    {{ m }}
  </div>
  {% endfor %}{% endif %}

  <form method="POST" class="space-y-5">
    {% csrf_token %}

    <!-- GPS SECTION -->
    <div class="bg-white rounded-2xl shadow-sm p-5">
      <h2 class="text-lg font-extrabold text-gray-900 mb-1">📍 GPS ya Mgahawa</h2>
      <p class="text-sm text-gray-500 mb-4">
        Bonyeza kwenye ramani kuweka mahali mgahawa ulipo. Au ingiza coordinates manually.
      </p>

      <div id="map" class="mb-4"></div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label class="block text-xs font-bold text-gray-700 mb-1">Latitude</label>
          <input type="number" step="any" name="latitude" id="latInput"
                 value="{% if restaurant.latitude is not None %}{{ restaurant.latitude }}{% endif %}"
                 placeholder="-6.792354"
                 class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 font-mono text-sm">
        </div>
        <div>
          <label class="block text-xs font-bold text-gray-700 mb-1">Longitude</label>
          <input type="number" step="any" name="longitude" id="lngInput"
                 value="{% if restaurant.longitude is not None %}{{ restaurant.longitude }}{% endif %}"
                 placeholder="39.208328"
                 class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 font-mono text-sm">
        </div>
      </div>

      <div class="flex gap-2 mt-3 flex-wrap">
        <button type="button" onclick="useMyLocation()"
                class="text-xs bg-orange-100 text-orange-700 font-bold px-3 py-2 rounded-lg hover:bg-orange-200 transition">
          📍 Tumia location yangu
        </button>
        <button type="button" onclick="clearLocation()"
                class="text-xs bg-gray-100 text-gray-700 font-bold px-3 py-2 rounded-lg hover:bg-gray-200 transition">
          ✕ Ondoa location
        </button>
      </div>
    </div>

    <!-- DELIVERY SECTION -->
    <div class="bg-white rounded-2xl shadow-sm p-5">
      <h2 class="text-lg font-extrabold text-gray-900 mb-1">🛵 Mipangilio ya Delivery</h2>
      <p class="text-sm text-gray-500 mb-4">
        Wateja wa nje ya radius hawatoweza kuagiza delivery. Wanakuja kuchukua (takeaway).
      </p>

      <label class="flex items-center gap-3 cursor-pointer mb-4">
        <input type="checkbox" name="delivery_enabled" id="deliveryEnabled"
               {% if settings.delivery_enabled %}checked{% endif %}
               class="w-5 h-5 text-orange-500 rounded focus:ring-orange-500">
        <span class="text-sm font-bold text-gray-900">Washa huduma ya delivery</span>
      </label>

      <div id="deliveryFields"
           class="grid grid-cols-1 md:grid-cols-3 gap-4 transition-opacity
                  {% if not settings.delivery_enabled %}opacity-40 pointer-events-none{% endif %}">
        <div>
          <label class="block text-xs font-bold text-gray-700 mb-1">Radius (km)</label>
          <input type="number" step="0.1" min="0.1" name="delivery_radius_km"
                 value="{{ settings.delivery_radius_km|default:'5' }}"
                 class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 text-sm">
          <p class="text-[10px] text-gray-400 mt-1">Umbali wa juu wa delivery</p>
        </div>
        <div>
          <label class="block text-xs font-bold text-gray-700 mb-1">Ada (TZS)</label>
          <input type="number" step="100" min="0" name="delivery_fee"
                 value="{{ settings.delivery_fee|floatformat:0|default:'0' }}"
                 class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 text-sm">
          <p class="text-[10px] text-gray-400 mt-1">0 = delivery bure</p>
        </div>
        <div>
          <label class="block text-xs font-bold text-gray-700 mb-1">Bure kuanzia (TZS)</label>
          <input type="number" step="1000" min="0" name="free_delivery_min_amount"
                 value="{{ settings.free_delivery_min_amount|floatformat:0|default:'0' }}"
                 class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 text-sm">
          <p class="text-[10px] text-gray-400 mt-1">0 = hakuna</p>
        </div>
      </div>
    </div>

    <button type="submit"
            class="w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3 rounded-xl shadow-lg transition">
      💾 Hifadhi Mipangilio
    </button>
  </form>
</main>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
// ─── Data kutoka Django (tumia default_if_none ili 0 isionekane kama None) ───
const initialLat = {{ restaurant.latitude|default_if_none:"null" }};
const initialLng = {{ restaurant.longitude|default_if_none:"null" }};
const initialRadius = {{ settings.delivery_radius_km|default:"5" }};

const DEFAULT_LAT = -6.792354;  // Dar es Salaam
const DEFAULT_LNG = 39.208328;

const startLat  = (initialLat !== null) ? initialLat : DEFAULT_LAT;
const startLng  = (initialLng !== null) ? initialLng : DEFAULT_LNG;
const startZoom = (initialLat !== null) ? 15 : 11;

const map = L.map('map').setView([startLat, startLng], startZoom);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '&copy; OpenStreetMap contributors',
  maxZoom: 19,
}).addTo(map);

let marker = null;
let radiusCircle = null;

function getRadiusMeters() {
  const v = parseFloat(document.querySelector('[name="delivery_radius_km"]').value);
  return (isFinite(v) && v > 0 ? v : 5) * 1000;
}

function updateRadiusCircle() {
  if (!marker) return;
  const pos = marker.getLatLng();
  const r = getRadiusMeters();
  if (radiusCircle) {
    radiusCircle.setLatLng(pos).setRadius(r);
  } else {
    radiusCircle = L.circle(pos, {
      radius: r,
      color: '#f97316',
      fillColor: '#f97316',
      fillOpacity: 0.12,
      weight: 2,
      dashArray: '8 4',
    }).addTo(map);
  }
}

function setMarker(lat, lng, syncInputs = true) {
  if (marker) {
    marker.setLatLng([lat, lng]);
  } else {
    marker = L.marker([lat, lng], { draggable: true }).addTo(map);
    marker.on('dragend', (e) => {
      const p = e.target.getLatLng();
      setMarker(p.lat, p.lng);
    });
  }
  if (syncInputs) {
    document.getElementById('latInput').value = lat.toFixed(7);
    document.getElementById('lngInput').value = lng.toFixed(7);
  }
  updateRadiusCircle();
}

function clearLocation() {
  if (marker) { marker.remove(); marker = null; }
  if (radiusCircle) { radiusCircle.remove(); radiusCircle = null; }
  document.getElementById('latInput').value = '';
  document.getElementById('lngInput').value = '';
}

// Render marker kama coords zipo
if (initialLat !== null && initialLng !== null) {
  setMarker(initialLat, initialLng, false);
}

map.on('click', (e) => setMarker(e.latlng.lat, e.latlng.lng));

document.getElementById('deliveryEnabled').addEventListener('change', (e) => {
  const f = document.getElementById('deliveryFields');
  f.classList.toggle('opacity-40', !e.target.checked);
  f.classList.toggle('pointer-events-none', !e.target.checked);
});

document.querySelector('[name="delivery_radius_km"]').addEventListener('input', updateRadiusCircle);

function useMyLocation() {
  if (!navigator.geolocation) {
    alert('Browser yako haiungi mkono GPS.');
    return;
  }
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = pos.coords.latitude, lng = pos.coords.longitude;
      map.setView([lat, lng], 16);
      setMarker(lat, lng);
    },
    (err) => alert('Imeshindwa kupata location: ' + err.message),
    { enableHighAccuracy: true, timeout: 10000 }
  );
}
</script>
</body>
</html>
"""

p.write_text(template, encoding="utf-8")
print(f"[OK] Template imeundwa: {p}")
