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

# ═══════════════════════════════════════════════════════════════
# 1. order_now_choice.html
# ═══════════════════════════════════════════════════════════════
save("order_now_choice.html", '''{% load static %}<!DOCTYPE html>
<html lang="sw"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316"><title>Agiza — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body{background:#f9fafb;font-family:system-ui,-apple-system,sans-serif;-webkit-tap-highlight-color:transparent}</style>
</head><body class="pb-10">

{% include "core/customer_app/partials/_sidebar.html" %}
<div class="main-wrapper min-h-screen">
  <section class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 text-white px-5 lg:px-10 pt-8 lg:pt-14 pb-12 rounded-b-[2.5rem] lg:rounded-b-none shadow-xl">
    <div class="max-w-3xl">
      <a href="{% url 'customer_app:dashboard' %}" class="inline-flex items-center gap-2 bg-white/20 px-3 py-2 rounded-full mb-3 hover:bg-white/30">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg>
        <span class="text-sm font-bold">Nyumbani</span>
      </a>
      <h1 class="text-4xl lg:text-6xl font-black">Agiza Sasa</h1>
      <p class="text-orange-100 text-lg lg:text-2xl mt-2">Chagua jinsi unataka kula leo</p>
    </div>
  </section>
  <main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-6 relative z-10 pb-8">
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <a href="{% url 'customer_app:queue_pick' %}" class="bg-white rounded-3xl shadow-lg p-8 lg:p-10 flex flex-col items-center text-center hover:shadow-xl transition">
        <div class="w-24 h-24 lg:w-28 lg:h-28 rounded-3xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-5xl shadow-lg mb-5">⏳</div>
        <p class="font-black text-gray-900 text-2xl lg:text-3xl">Wahi Foleni</p>
        <p class="text-base text-gray-500 mt-2">Shikilia nafasi dakika 15 kwenye mgahawa</p>
        <span class="mt-4 bg-purple-100 text-purple-700 font-bold px-4 py-2 rounded-full text-sm">⏱️ 15 min hold</span>
      </a>
      <a href="{% url 'customer_app:delivery_setup' %}" class="bg-white rounded-3xl shadow-lg p-8 lg:p-10 flex flex-col items-center text-center hover:shadow-xl transition">
        <div class="w-24 h-24 lg:w-28 lg:h-28 rounded-3xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center text-5xl shadow-lg mb-5">🛵</div>
        <p class="font-black text-gray-900 text-2xl lg:text-3xl">Delivery</p>
        <p class="text-base text-gray-500 mt-2">Agiza chakula kikuletewe nyumbani</p>
        <span class="mt-4 bg-green-100 text-green-700 font-bold px-4 py-2 rounded-full text-sm">🎁 + Points</span>
      </a>
    </div>
  </main>
</div>
</body></html>''')

# ═══════════════════════════════════════════════════════════════
# 2. queue_pick_restaurant.html
# ═══════════════════════════════════════════════════════════════
save("queue_pick_restaurant.html", '''{% load static %}<!DOCTYPE html>
<html lang="sw"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Chagua Mgahawa</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body{background:#f9fafb;font-family:system-ui,-apple-system,sans-serif}</style>
</head><body class="pb-10">

{% include "core/customer_app/partials/_sidebar.html" %}
<div class="main-wrapper min-h-screen">
  <section class="bg-gradient-to-br from-orange-500 to-red-600 text-white px-5 lg:px-10 pt-8 pb-10 rounded-b-3xl shadow-xl">
    <div class="max-w-3xl">
      <a href="{% url 'customer_app:order_now' %}" class="inline-flex items-center gap-2 bg-white/20 px-3 py-2 rounded-full mb-3 hover:bg-white/30">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg><span class="text-sm font-bold">Nyuma</span>
      </a>
      <h1 class="text-3xl lg:text-5xl font-black">⏳ Wahi Foleni</h1>
      <p class="text-orange-100 text-base lg:text-xl mt-2">Chagua mgahawa ulio karibu nawe</p>
    </div>
  </section>
  <main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-4 relative z-10 pb-8">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl bg-white shadow-md border-l-4 {% if m.tags == 'error' %}border-red-500 text-red-800{% else %}border-green-500 text-green-800{% endif %} mb-3 text-sm font-medium">{{ m }}</div>
    {% endfor %}{% endif %}

    <div class="bg-white rounded-2xl shadow-md p-4 mb-4 flex items-center justify-between flex-wrap gap-2">
      <button id="gpsBtn" onclick="requestGPS()" class="bg-orange-100 text-orange-700 font-bold px-4 py-2 rounded-full hover:bg-orange-200">📍 <span id="gpsStatus">Weka location</span></button>
      <span id="gpsHint" class="text-sm text-gray-500">Location itasaidia kupanga kwa umbali</span>
    </div>

    <div class="space-y-3">
      {% for r in restaurants %}
      <div data-restaurant-id="{{ r.id }}" class="restaurant-card bg-white rounded-2xl shadow-sm p-4 flex items-center gap-3">
        <div class="w-14 h-14 rounded-xl bg-gradient-to-br from-orange-100 to-red-100 flex items-center justify-center text-2xl flex-shrink-0">🍽️</div>
        <div class="flex-1 min-w-0">
          <p class="font-black text-lg text-gray-900 truncate">{{ r.name }}</p>
          <p class="text-sm text-gray-500 truncate">{{ r.region }}</p>
          <p class="distance-badge text-sm font-bold text-orange-600 mt-1 hidden"></p>
        </div>
        <form method="POST" action="{% url 'customer_app:queue_join' restaurant_id=r.id %}" class="flex-shrink-0">
          {% csrf_token %}
          <input type="hidden" name="phone" value="{{ preference.phone }}">
          <button type="submit" class="bg-purple-500 hover:bg-purple-600 text-white font-bold px-4 py-2 rounded-lg text-sm">Chagua →</button>
        </form>
      </div>
      {% empty %}
      <p class="text-center text-gray-500 py-8 bg-white rounded-2xl">Hakuna migahawa kwa sasa.</p>
      {% endfor %}
    </div>

    <p class="text-sm text-gray-500 text-center mt-5 bg-yellow-50 p-3 rounded-xl">⏱️ Nafasi itashikiliwa kwa <strong>dakika 15</strong>. Baada ya hapo itachukuliwa na mtu mwingine.</p>
  </main>
</div>

<script>
const RESTAURANTS_GEO = {{ restaurants_geo|safe }};
let userLocation = null;
function haversine(a,b,c,d){const R=6371;const dLat=(c-a)*Math.PI/180;const dLon=(d-b)*Math.PI/180;const x=Math.sin(dLat/2)**2+Math.cos(a*Math.PI/180)*Math.cos(c*Math.PI/180)*Math.sin(dLon/2)**2;return R*2*Math.atan2(Math.sqrt(x),Math.sqrt(1-x));}
function requestGPS(){
  if(!navigator.geolocation){alert("Hakuna GPS.");return;}
  document.getElementById("gpsStatus").textContent="Inatafuta...";
  navigator.geolocation.getCurrentPosition(
    (pos)=>{
      userLocation={lat:pos.coords.latitude,lng:pos.coords.longitude};
      document.getElementById("gpsStatus").textContent="Imepatikana ✓";
      document.getElementById("gpsBtn").className="bg-green-100 text-green-700 font-bold px-4 py-2 rounded-full";
      updateDistances();
    },
    (err)=>{document.getElementById("gpsStatus").textContent="Imeshindwa";alert(err.message);},
    {enableHighAccuracy:true,timeout:10000}
  );
}
function updateDistances(){
  if(!userLocation)return;
  document.querySelectorAll(".restaurant-card").forEach(card=>{
    const r=RESTAURANTS_GEO.find(x=>x.id===card.dataset.restaurantId);
    if(!r||!r.lat)return;
    const d=haversine(userLocation.lat,userLocation.lng,r.lat,r.lng);
    const b=card.querySelector(".distance-badge");
    b.textContent=`📍 ${d.toFixed(1)} km kutoka kwako`;
    b.classList.remove("hidden");
  });
  const container=document.querySelector(".space-y-3");
  const cards=Array.from(container.querySelectorAll(".restaurant-card"));
  cards.sort((a,b)=>{
    const ra=RESTAURANTS_GEO.find(x=>x.id===a.dataset.restaurantId)||{};
    const rb=RESTAURANTS_GEO.find(x=>x.id===b.dataset.restaurantId)||{};
    const da=(ra.lat)?haversine(userLocation.lat,userLocation.lng,ra.lat,ra.lng):9999;
    const db=(rb.lat)?haversine(userLocation.lat,userLocation.lng,rb.lat,rb.lng):9999;
    return da-db;
  });
  cards.forEach(c=>container.appendChild(c));
}
</script>
</body></html>''')

# ═══════════════════════════════════════════════════════════════
# 3. queue_hold.html
# ═══════════════════════════════════════════════════════════════
save("queue_hold.html", '''{% load static %}<!DOCTYPE html>
<html lang="sw"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Nafasi Yako</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body{background:#f9fafb;font-family:system-ui,-apple-system,sans-serif}</style>
</head><body class="pb-10">
<main class="max-w-lg mx-auto px-4 pt-8 pb-10">

  {% if ticket.status == "HOLDING" %}
  <div class="bg-gradient-to-br from-purple-600 to-indigo-700 rounded-3xl shadow-2xl p-6 text-white text-center mb-5">
    <div class="text-5xl mb-3">⏱️</div>
    <p class="text-purple-200 text-sm uppercase font-bold tracking-wider">Nafasi yako inashikiliwa</p>
    <p id="countdown" class="text-7xl font-black mt-2 mb-2">15:00</p>
    <p class="text-purple-200 text-base">kwenye <strong>{{ ticket.restaurant.name }}</strong></p>
  </div>

  <div class="bg-white rounded-2xl shadow-md p-5 mb-4">
    <p class="text-xs text-gray-500 uppercase font-bold mb-1">Namba ya simu</p>
    <p class="font-black text-lg text-gray-900">{{ ticket.phone }}</p>
    <p class="text-sm text-gray-500 mt-2">Tutakupigia simu kwa namba hii.</p>
  </div>

  {% if ticket.points_awarded > 0 %}
  <div class="bg-green-50 border border-green-200 rounded-2xl p-4 mb-4 text-green-800">
    <p class="font-bold">🎁 Umepata points {{ ticket.points_awarded }}!</p>
    <p class="text-sm mt-1">Points zitaongezwa kwenye rewards yako.</p>
  </div>
  {% endif %}

  <a href="{% url 'customer_app:preorder_menu' restaurant_id=ticket.restaurant.id %}" class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-black py-4 rounded-xl text-lg text-center shadow-lg transition mb-3">🍽️ Endelea Kuagiza</a>

  <form method="POST" action="{% url 'customer_app:queue_cancel' ticket_id=ticket.id %}">
    {% csrf_token %}
    <button type="submit" class="w-full text-gray-500 font-bold py-3 rounded-xl hover:bg-gray-100 transition">✕ Acha Nafasi</button>
  </form>

  {% elif ticket.status == "EXPIRED" %}
  <div class="bg-red-50 border border-red-200 rounded-3xl p-8 text-center">
    <div class="text-6xl mb-3">⏰</div>
    <h1 class="text-2xl font-black text-red-800 mb-2">Nafasi Imechukuliwa!</h1>
    <p class="text-base text-red-700 mb-5">Muda wa dakika 15 umepita. Mtu mwingine amechukua nafasi yako.</p>
    <a href="{% url 'customer_app:queue_pick' %}" class="inline-block bg-orange-500 text-white font-bold px-6 py-3 rounded-xl">🔄 Jaribu Tena</a>
  </div>

  {% else %}
  <div class="bg-gray-50 border border-gray-200 rounded-3xl p-8 text-center">
    <div class="text-6xl mb-3">✕</div>
    <h1 class="text-2xl font-black text-gray-800 mb-2">Nafasi Imeachwa</h1>
    <a href="{% url 'customer_app:queue_pick' %}" class="inline-block bg-orange-500 text-white font-bold px-6 py-3 rounded-xl mt-3">🔄 Anza Tena</a>
  </div>
  {% endif %}

</main>

{% if ticket.status == "HOLDING" %}
<script>
let secs = {{ seconds_remaining }};
const el = document.getElementById("countdown");
function tick() {
  if (secs <= 0) { el.textContent = "00:00"; location.reload(); return; }
  const m = Math.floor(secs / 60);
  const s = secs % 60;
  el.textContent = String(m).padStart(2,'0') + ":" + String(s).padStart(2,'0');
  secs--;
}
tick();
setInterval(tick, 1000);
</script>
{% endif %}
</body></html>''')

# ═══════════════════════════════════════════════════════════════
# 4. delivery_setup.html
# ═══════════════════════════════════════════════════════════════
save("delivery_setup.html", '''{% load static %}<!DOCTYPE html>
<html lang="sw"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Delivery</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body{background:#f9fafb;font-family:system-ui,-apple-system,sans-serif}</style>
</head><body class="pb-10">

{% include "core/customer_app/partials/_sidebar.html" %}
<div class="main-wrapper min-h-screen">
  <section class="bg-gradient-to-br from-orange-500 to-red-600 text-white px-5 lg:px-10 pt-8 pb-10 rounded-b-3xl shadow-xl">
    <div class="max-w-3xl">
      <a href="{% url 'customer_app:order_now' %}" class="inline-flex items-center gap-2 bg-white/20 px-3 py-2 rounded-full mb-3 hover:bg-white/30">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg><span class="text-sm font-bold">Nyuma</span>
      </a>
      <h1 class="text-3xl lg:text-5xl font-black">🛵 Delivery</h1>
      <p class="text-orange-100 text-base lg:text-xl mt-2">Tuelekeze chakula kikufikie</p>
    </div>
  </section>
  <main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-4 relative z-10 pb-8">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl bg-white shadow-md border-l-4 {% if m.tags == 'error' %}border-red-500 text-red-800{% else %}border-green-500 text-green-800{% endif %} mb-3 text-sm font-medium">{{ m }}</div>
    {% endfor %}{% endif %}

    <form method="POST" action="{% url 'customer_app:delivery_confirm' %}" class="bg-white rounded-3xl shadow-lg p-6 lg:p-8 space-y-5">
      {% csrf_token %}

      <div>
        <label class="block text-base font-bold text-gray-700 mb-2">🏪 Chagua Mgahawa</label>
        <select name="restaurant_id" required class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium">
          {% for r in restaurants %}
          <option value="{{ r.id }}">{{ r.name }} — {{ r.region }}</option>
          {% endfor %}
        </select>
      </div>

      <div>
        <label class="block text-base font-bold text-gray-700 mb-2">📞 Namba ya Simu</label>
        <input type="tel" name="phone" value="{{ preference.phone }}" required class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium">
      </div>

      <div>
        <label class="block text-base font-bold text-gray-700 mb-2">🏠 Anwani / Maelezo</label>
        <textarea name="address" rows="2" required placeholder="Mfano: Nyumba namba 12, Mikocheni B..." class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base"></textarea>
      </div>

      <div class="bg-blue-50 border border-blue-200 rounded-xl p-4">
        <p class="text-sm font-bold text-blue-900 mb-2">📍 Location yako</p>
        <p class="text-xs text-blue-700 mb-3">Ni lazima uwe ndani ya eneo maarufu (Mikocheni, Masaki, Kariakoo...)</p>
        <button type="button" id="gpsBtn" onclick="requestGPS()" class="bg-orange-500 text-white font-bold px-4 py-2 rounded-lg text-sm">📍 Pata GPS yangu</button>
        <p id="gpsStatus" class="text-xs text-gray-600 mt-2">Bado haijapatikana</p>
        <input type="hidden" name="lat" id="latInput">
        <input type="hidden" name="lng" id="lngInput">
      </div>

      <button type="submit" id="submitBtn" disabled class="w-full bg-orange-500 hover:bg-orange-600 disabled:opacity-50 disabled:cursor-not-allowed text-white font-black py-4 rounded-xl text-lg shadow-lg transition">
        ✅ Thibitisha Delivery
      </button>
    </form>

    <div class="mt-5 bg-white rounded-2xl shadow-sm p-5">
      <p class="text-sm font-bold text-gray-700 mb-2">🗺️ Maeneo Yanayojulikana:</p>
      <div class="flex flex-wrap gap-2">
        {% for a in areas %}
        <span class="bg-gray-100 text-gray-700 text-xs font-bold px-3 py-1 rounded-full">{{ a.name }}</span>
        {% endfor %}
      </div>
    </div>
  </main>
</div>

<script>
const AREAS_GEO = {{ areas_geo|safe }};
function haversine(a,b,c,d){const R=6371;const dLat=(c-a)*Math.PI/180;const dLon=(d-b)*Math.PI/180;const x=Math.sin(dLat/2)**2+Math.cos(a*Math.PI/180)*Math.cos(c*Math.PI/180)*Math.sin(dLon/2)**2;return R*2*Math.atan2(Math.sqrt(x),Math.sqrt(1-x));}
function requestGPS(){
  if(!navigator.geolocation){alert("Hakuna GPS.");return;}
  document.getElementById("gpsStatus").textContent="Inatafuta...";
  navigator.geolocation.getCurrentPosition(
    (pos)=>{
      const lat=pos.coords.latitude, lng=pos.coords.longitude;
      document.getElementById("latInput").value=lat;
      document.getElementById("lngInput").value=lng;
      let matched=null;
      for(const a of AREAS_GEO){
        const d=haversine(lat,lng,a.lat,a.lng);
        if(d<=a.radius_km){matched={name:a.name,km:d};break;}
      }
      if(matched){
        document.getElementById("gpsStatus").innerHTML=`✅ Uko ndani ya <strong>${matched.name}</strong> (${matched.km.toFixed(1)} km kutoka kituo)`;
        document.getElementById("gpsStatus").className="text-sm text-green-700 font-bold mt-2";
        document.getElementById("submitBtn").disabled=false;
      }else{
        document.getElementById("gpsStatus").innerHTML="❌ Uko nje ya maeneo yanayojulikana. Chagua eneo lingine.";
        document.getElementById("gpsStatus").className="text-sm text-red-600 font-bold mt-2";
        document.getElementById("submitBtn").disabled=true;
      }
    },
    (err)=>{document.getElementById("gpsStatus").textContent="Imeshindwa: "+err.message;},
    {enableHighAccuracy:true,timeout:10000}
  );
}
</script>
</body></html>''')

# ═══════════════════════════════════════════════════════════════
# 5. rewards.html
# ═══════════════════════════════════════════════════════════════
save("rewards.html", '''{% load static %}<!DOCTYPE html>
<html lang="sw"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Rewards</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body{background:#f9fafb;font-family:system-ui,-apple-system,sans-serif}</style>
</head><body class="pb-10">

{% include "core/customer_app/partials/_sidebar.html" %}
<div class="main-wrapper min-h-screen">
  <section class="bg-gradient-to-br from-purple-600 via-purple-700 to-indigo-800 text-white px-5 lg:px-10 pt-8 lg:pt-14 pb-16 rounded-b-[2.5rem] shadow-xl">
    <div class="max-w-3xl">
      <h1 class="text-4xl lg:text-6xl font-black">🎁 Rewards Zako</h1>
      <p class="text-purple-200 text-lg lg:text-xl mt-2">Karibu, {{ preference.full_name }}</p>
      <div class="mt-6 bg-white/20 backdrop-blur-sm rounded-2xl p-5 inline-block">
        <p class="text-purple-100 text-sm uppercase font-bold">Points zako</p>
        <p class="text-5xl lg:text-7xl font-black">{{ total_points }}</p>
      </div>
    </div>
  </section>
  <main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-8 relative z-10 pb-8">

    {% if can_redeem %}
    <div class="bg-gradient-to-br from-yellow-400 to-orange-500 rounded-3xl shadow-xl p-6 mb-5 text-white">
      <p class="font-black text-2xl mb-1">🎉 Umefikia points {{ min_pts }}!</p>
      <p class="text-base text-orange-100 mb-3">Unaweza kutumia points kupata punguzo la TZS {{ reward_val|floatformat:0 }} kwenye order yako ijayo.</p>
      <a href="{% url 'customer_app:explore' %}" class="inline-block bg-white text-orange-600 font-black px-5 py-3 rounded-xl">Chagua Mgahawa →</a>
    </div>
    {% else %}
    <div class="bg-white rounded-2xl shadow-md p-5 mb-5">
      <p class="text-base text-gray-700">Unahitaji <strong class="text-orange-600">{{ min_pts }} points</strong> kupata punguzo la <strong>TZS {{ reward_val|floatformat:0 }}</strong>.</p>
      <p class="text-sm text-gray-500 mt-2">Bado points {{ min_pts|add:"-"|add:total_points }} zaidi!</p>
    </div>
    {% endif %}

    {% if transactions %}
    <div class="bg-white rounded-2xl shadow-md p-5">
      <h2 class="text-xl font-black text-gray-900 mb-4">Historia ya Points</h2>
      <div class="space-y-2">
        {% for t in transactions %}
        <div class="flex justify-between items-center py-2 border-b last:border-0">
          <div>
            <p class="font-bold text-sm text-gray-900">{{ t.description }}</p>
            <p class="text-xs text-gray-400">{{ t.created_at|date:"d M Y, H:i" }}</p>
          </div>
          <span class="font-black text-lg {% if t.points > 0 %}text-green-600{% else %}text-red-500{% endif %}">
            {% if t.points > 0 %}+{% endif %}{{ t.points }}
          </span>
        </div>
        {% endfor %}
      </div>
    </div>
    {% else %}
    <div class="bg-white rounded-2xl shadow-md p-8 text-center">
      <div class="text-6xl mb-3">🎁</div>
      <p class="text-lg font-bold text-gray-900 mb-2">Bado hujapata points</p>
      <p class="text-base text-gray-500 mb-4">Jiunge foleni au omba delivery kupata points!</p>
      <a href="{% url 'customer_app:order_now' %}" class="inline-block bg-orange-500 text-white font-bold px-6 py-3 rounded-xl">Anza Sasa →</a>
    </div>
    {% endif %}
  </main>
</div>
</body></html>''')

# ═══════════════════════════════════════════════════════════════
# 6. explore.html
# ═══════════════════════════════════════════════════════════════
save("explore.html", '''{% load static %}<!DOCTYPE html>
<html lang="sw"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Gundua</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body{background:#f9fafb;font-family:system-ui,-apple-system,sans-serif}</style>
</head><body class="pb-10">

{% include "core/customer_app/partials/_sidebar.html" %}
<div class="main-wrapper min-h-screen">
  <section class="bg-gradient-to-br from-orange-500 to-red-600 text-white px-5 lg:px-10 pt-8 pb-10 rounded-b-3xl shadow-xl">
    <div class="max-w-3xl">
      <h1 class="text-3xl lg:text-5xl font-black">🔍 Gundua Migahawa</h1>
      <p class="text-orange-100 text-base lg:text-xl mt-2">Karibu, {{ preference.full_name }}</p>
      <a href="{% url 'customer_app:scan_qr' %}?auto=1" class="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm px-5 py-3 rounded-full mt-4 hover:bg-white/30">
        <span class="text-2xl">📷</span><span class="font-bold">Scan QR ya Meza</span>
      </a>
    </div>
  </section>
  <main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-4 relative z-10 pb-8">

    <div class="bg-white rounded-2xl shadow-md p-4 mb-4 flex items-center justify-between flex-wrap gap-2">
      <button id="gpsBtn" onclick="requestGPS()" class="bg-orange-100 text-orange-700 font-bold px-4 py-2 rounded-full hover:bg-orange-200">📍 <span id="gpsStatus">Weka location</span></button>
    </div>

    <div class="space-y-3">
      {% for r in restaurants %}
      <a href="{% url 'customer_app:preorder_menu' restaurant_id=r.id %}" data-restaurant-id="{{ r.id }}" class="restaurant-card bg-white rounded-2xl shadow-sm p-4 flex items-center gap-3 hover:shadow-md transition">
        <div class="w-14 h-14 rounded-xl bg-gradient-to-br from-orange-100 to-red-100 flex items-center justify-center text-2xl flex-shrink-0">🍽️</div>
        <div class="flex-1 min-w-0">
          <p class="font-black text-lg text-gray-900 truncate">{{ r.name }}</p>
          <p class="text-sm text-gray-500 truncate">{{ r.region }} • {{ r.get_category_display }}</p>
          <p class="distance-badge text-sm font-bold text-orange-600 mt-1 hidden"></p>
        </div>
        <span class="text-orange-500 text-2xl">→</span>
      </a>
      {% empty %}
      <p class="text-center text-gray-500 py-8 bg-white rounded-2xl">Hakuna migahawa.</p>
      {% endfor %}
    </div>
  </main>
</div>

<script>
const RESTAURANTS_GEO = {{ restaurants_geo|safe }};
let userLocation = null;
function haversine(a,b,c,d){const R=6371;const dLat=(c-a)*Math.PI/180;const dLon=(d-b)*Math.PI/180;const x=Math.sin(dLat/2)**2+Math.cos(a*Math.PI/180)*Math.cos(c*Math.PI/180)*Math.sin(dLon/2)**2;return R*2*Math.atan2(Math.sqrt(x),Math.sqrt(1-x));}
function requestGPS(){
  if(!navigator.geolocation)return;
  document.getElementById("gpsStatus").textContent="Inatafuta...";
  navigator.geolocation.getCurrentPosition(
    (pos)=>{
      userLocation={lat:pos.coords.latitude,lng:pos.coords.longitude};
      document.getElementById("gpsStatus").textContent="Imepatikana ✓";
      document.getElementById("gpsBtn").className="bg-green-100 text-green-700 font-bold px-4 py-2 rounded-full";
      updateDistances();
    },
    (err)=>{document.getElementById("gpsStatus").textContent="Imeshindwa";},
    {enableHighAccuracy:true,timeout:10000}
  );
}
function updateDistances(){
  if(!userLocation)return;
  document.querySelectorAll(".restaurant-card").forEach(card=>{
    const r=RESTAURANTS_GEO.find(x=>x.id===card.dataset.restaurantId);
    if(!r||!r.lat)return;
    const d=haversine(userLocation.lat,userLocation.lng,r.lat,r.lng);
    const b=card.querySelector(".distance-badge");
    let label=`📍 ${d.toFixed(1)} km`;
    if(r.delivery_enabled){
      if(d<=r.radius_km) label+=` · 🛵 ${r.delivery_fee>0?'TZS '+r.delivery_fee.toLocaleString():'BURE'}`;
      else label+=` · ❌ Nje ya delivery`;
    }
    b.textContent=label;
    b.classList.remove("hidden");
  });
  const container=document.querySelector(".space-y-3");
  const cards=Array.from(container.querySelectorAll(".restaurant-card"));
  cards.sort((a,b)=>{
    const ra=RESTAURANTS_GEO.find(x=>x.id===a.dataset.restaurantId)||{};
    const rb=RESTAURANTS_GEO.find(x=>x.id===b.dataset.restaurantId)||{};
    const da=(ra.lat)?haversine(userLocation.lat,userLocation.lng,ra.lat,ra.lng):9999;
    const db=(rb.lat)?haversine(userLocation.lat,userLocation.lng,rb.lat,rb.lng):9999;
    return da-db;
  });
  cards.forEach(c=>container.appendChild(c));
}
</script>
</body></html>''')

print("\n[OK] Templates 6 zimeandikwa")
