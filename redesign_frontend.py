from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")

def backup(path):
    p = Path(path)
    if p.exists():
        b = p.with_suffix(f".bak_{ts}.html")
        b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"[OK] Backup: {b.name}")

# ═══════════════════════════════════════════════════════════════
# 1. _sidebar.html partial (shared by dashboard + settings)
# ═══════════════════════════════════════════════════════════════
partials_dir = Path("templates/core/customer_app/partials")
partials_dir.mkdir(parents=True, exist_ok=True)

sidebar = '''{% comment %}Sidebar partial — requires `preference` in context{% endcomment %}
<style>
  .sidebar {
    position: fixed; left: 0; top: 0; height: 100vh; width: 280px;
    background: white; z-index: 50;
    box-shadow: 4px 0 24px rgba(0,0,0,0.08);
    transition: width 0.3s ease, transform 0.3s ease;
    display: flex; flex-direction: column;
  }
  .sidebar.collapsed { width: 88px; }
  .sidebar.collapsed .nav-label { display: none; }
  .sidebar.collapsed .sidebar-user-info { display: none; }
  .sidebar.collapsed .nav-item { justify-content: center; padding: 1rem 0.5rem; }
  @media (max-width: 1023px) {
    .sidebar { width: 280px; transform: translateX(-100%); }
    .sidebar.open { transform: translateX(0); }
  }
  .main-wrapper { margin-left: 0; transition: margin-left 0.3s ease; }
  @media (min-width: 1024px) {
    .main-wrapper { margin-left: 280px; }
    body.sidebar-collapsed .main-wrapper { margin-left: 88px; }
  }
  .sidebar-overlay {
    position: fixed; inset: 0; background: rgba(0,0,0,0.5); z-index: 40;
    opacity: 0; visibility: hidden; transition: 0.3s;
  }
  .sidebar-overlay.active { opacity: 1; visibility: visible; }
  @media (min-width: 1024px) { .sidebar-overlay { display: none; } }
  .nav-item {
    display: flex; align-items: center; gap: 0.75rem;
    padding: 0.875rem 1rem; border-radius: 0.75rem;
    color: #4b5563; font-weight: 700; font-size: 1rem;
    transition: all 0.15s ease;
  }
  .nav-item:hover { background: #fff7ed; color: #f97316; }
  .nav-item.active { background: linear-gradient(to right, #f97316, #ef4444); color: white; }
  .nav-icon { font-size: 1.75rem; flex-shrink: 0; line-height: 1; }
</style>

<div id="sidebarOverlay" class="sidebar-overlay" onclick="closeMobileSidebar()"></div>

<aside id="sidebar" class="sidebar">
  <div class="p-4 border-b border-gray-100 flex items-center justify-between gap-2">
    <div class="flex items-center gap-3 overflow-hidden min-w-0">
      <div class="w-12 h-12 rounded-2xl bg-gradient-to-br from-orange-500 to-red-600 flex items-center justify-center text-white font-black text-xl shadow-lg flex-shrink-0">
        {{ preference.full_name|first|upper }}
      </div>
      <div class="sidebar-user-info min-w-0">
        <p class="text-xs text-gray-500 font-medium">Karibu,</p>
        <p class="text-sm font-black text-gray-900 truncate">{{ preference.full_name }}</p>
      </div>
    </div>
    <button onclick="toggleCollapse()" class="hidden lg:flex p-2 rounded-lg hover:bg-gray-100 text-gray-500 flex-shrink-0" title="Collapse">
      <svg id="collapseIcon" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 19l-7-7 7-7m8 14l-7-7 7-7"/>
      </svg>
    </button>
  </div>
  <nav class="flex-1 overflow-y-auto p-3 space-y-1">
    <a href="{% url 'customer_app:scan_qr' %}?auto=1" class="nav-item">
      <span class="nav-icon">📷</span><span class="nav-label">Scan QR</span>
    </a>
    <a href="{% url 'customer_app:delivery_browse' %}" class="nav-item">
      <span class="nav-icon">🛍️</span><span class="nav-label">Order now</span>
    </a>
    <a href="{% url 'customer_app:explore' %}" class="nav-item">
      <span class="nav-icon">🍽️</span><span class="nav-label">Menu</span>
    </a>
    <a href="{% url 'customer_app:my_orders' %}" class="nav-item">
      <span class="nav-icon">📦</span><span class="nav-label">Oda Zangu</span>
    </a>
    <a href="{% url 'customer_app:rewards' %}" class="nav-item">
      <span class="nav-icon">🎁</span><span class="nav-label">Rewards</span>
    </a>
    <a href="{% url 'customer_app:explore' %}" class="nav-item">
      <span class="nav-icon">🔍</span><span class="nav-label">Gundua</span>
    </a>
    <a href="{% url 'customer_app:dashboard' %}?gps=1#restaurants" class="nav-item">
      <span class="nav-icon">📍</span><span class="nav-label">My Location</span>
    </a>
    <a href="{% url 'customer_app:settings' %}" class="nav-item">
      <span class="nav-icon">⚙️</span><span class="nav-label">Settings</span>
    </a>
  </nav>
</aside>

<script>
  function toggleCollapse() {
    document.body.classList.toggle('sidebar-collapsed');
    const icon = document.getElementById('collapseIcon');
    if (icon) {
      const p = icon.querySelector('path');
      p.setAttribute('d', document.body.classList.contains('sidebar-collapsed')
        ? 'M13 5l7 7-7 7M5 5l7 7-7 7'
        : 'M11 19l-7-7 7-7m8 14l-7-7 7-7');
    }
    localStorage.setItem('sidebarCollapsed', document.body.classList.contains('sidebar-collapsed'));
  }
  function openMobileSidebar() {
    document.getElementById('sidebar').classList.add('open');
    document.getElementById('sidebarOverlay').classList.add('active');
  }
  function closeMobileSidebar() {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('sidebarOverlay').classList.remove('active');
  }
  if (window.innerWidth >= 1024 && localStorage.getItem('sidebarCollapsed') === 'true') {
    document.body.classList.add('sidebar-collapsed');
    const icon = document.getElementById('collapseIcon');
    if (icon) icon.querySelector('path').setAttribute('d', 'M13 5l7 7-7 7M5 5l7 7-7 7');
  }
</script>
'''

(partials_dir / "_sidebar.html").write_text(sidebar, encoding="utf-8")
print("[OK] partials/_sidebar.html imeundwa")

# ═══════════════════════════════════════════════════════════════
# 2. dashboard.html — full redesign
# ═══════════════════════════════════════════════════════════════
p = Path("templates/core/customer_app/dashboard.html")
backup(p)

dashboard = '''{% load static %}<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316">
<title>Nyumbani — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
  body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; -webkit-tap-highlight-color: transparent; }
  .hide-scrollbar::-webkit-scrollbar { display: none; }
  .hide-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
  @keyframes pulse-dot { 0%,100%{opacity:1} 50%{opacity:0.4} }
  .pulse-dot { animation: pulse-dot 1.5s ease-in-out infinite; }
  .card-press { transition: transform 0.15s ease, box-shadow 0.2s ease; }
  .card-press:active { transform: scale(0.97); }
  @media (min-width: 1024px) {
    .card-hover { transition: transform 0.2s ease, box-shadow 0.2s ease; }
    .card-hover:hover { transform: translateY(-2px); box-shadow: 0 12px 24px -8px rgba(0,0,0,0.12); }
  }
</style>
</head>
<body class="pb-24 lg:pb-8">

{% include "core/customer_app/partials/_sidebar.html" %}

<div class="main-wrapper min-h-screen">

  <!-- Mobile topbar -->
  <div class="lg:hidden sticky top-0 z-30 bg-white/95 backdrop-blur-sm border-b border-gray-100 px-4 py-3 flex items-center gap-3">
    <button onclick="openMobileSidebar()" class="p-2 rounded-lg hover:bg-gray-100">
      <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/>
      </svg>
    </button>
    <span class="font-black text-lg">MDS App</span>
  </div>

  <!-- WELCOME HERO -->
  <section class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 text-white px-5 lg:px-10 pt-8 lg:pt-14 pb-12 lg:pb-16 rounded-b-[2.5rem] lg:rounded-b-none shadow-xl relative overflow-hidden">
    <div class="absolute -top-10 -right-10 w-40 h-40 bg-white/10 rounded-full"></div>
    <div class="absolute -bottom-8 -left-8 w-32 h-32 bg-white/10 rounded-full"></div>
    <div class="relative z-10 max-w-6xl">
      <p class="text-orange-100 text-base lg:text-xl font-medium mb-2">{{ greeting }} 👋</p>
      <h1 class="text-4xl lg:text-7xl font-black leading-tight mb-3">
        Karibu, {{ preference.full_name }}
      </h1>
      <p class="text-orange-100 text-lg lg:text-2xl font-medium mb-6">Leo una njaa ya nini?</p>
      <div class="flex flex-wrap gap-2 lg:gap-3">
        {% if loyalty %}
        <div class="bg-white/20 backdrop-blur-sm rounded-full px-4 py-2 text-sm lg:text-base font-bold">⭐ {{ loyalty.points_balance }} pts</div>
        {% endif %}
        {% if active_count %}
        <div class="bg-white/20 backdrop-blur-sm rounded-full px-4 py-2 text-sm lg:text-base font-bold">📋 {{ active_count }} hai</div>
        {% endif %}
        {% if total_spent %}
        <div class="bg-white/20 backdrop-blur-sm rounded-full px-4 py-2 text-sm lg:text-base font-bold">💰 TZS {{ total_spent|floatformat:0 }}</div>
        {% endif %}
      </div>
    </div>
  </section>

  <main class="max-w-6xl mx-auto px-4 lg:px-10 -mt-6 lg:-mt-8 relative z-10 pb-8">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl bg-white shadow-md border-l-4 mb-4 {% if m.tags == 'error' %}border-red-500 text-red-800{% else %}border-green-500 text-green-800{% endif %} text-sm font-medium">{{ m }}</div>
    {% endfor %}{% endif %}

    <!-- BIG SHORTCUTS -->
    <div class="mb-10">
      <h2 class="text-2xl lg:text-3xl font-black text-gray-900 mb-5">Anza Haraka</h2>
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-3 lg:gap-5">
        <a href="{% url 'customer_app:explore' %}" class="card-press card-hover bg-white rounded-3xl shadow-lg p-6 lg:p-8 flex flex-col items-center text-center">
          <div class="w-20 h-20 lg:w-24 lg:h-24 rounded-3xl bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-4xl lg:text-5xl shadow-lg mb-4">🍽️</div>
          <p class="font-black text-gray-900 text-xl lg:text-2xl">Menu</p>
          <p class="text-sm lg:text-base text-gray-500 mt-1">Vyakula vya leo</p>
        </a>
        <a href="{% url 'customer_app:scan_qr' %}?auto=1" class="card-press card-hover bg-white rounded-3xl shadow-lg p-6 lg:p-8 flex flex-col items-center text-center">
          <div class="w-20 h-20 lg:w-24 lg:h-24 rounded-3xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-4xl lg:text-5xl shadow-lg mb-4">📷</div>
          <p class="font-black text-gray-900 text-xl lg:text-2xl">Scan QR</p>
          <p class="text-sm lg:text-base text-gray-500 mt-1">Ingia mezani</p>
        </a>
        <a href="{% url 'customer_app:delivery_browse' %}" class="card-press card-hover bg-white rounded-3xl shadow-lg p-6 lg:p-8 flex flex-col items-center text-center">
          <div class="w-20 h-20 lg:w-24 lg:h-24 rounded-3xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center text-4xl lg:text-5xl shadow-lg mb-4">🛍️</div>
          <p class="font-black text-gray-900 text-xl lg:text-2xl">Order Now</p>
          <p class="text-sm lg:text-base text-gray-500 mt-1">Agiza haraka</p>
        </a>
        <a href="{% url 'customer_app:explore' %}" class="card-press card-hover bg-white rounded-3xl shadow-lg p-6 lg:p-8 flex flex-col items-center text-center">
          <div class="w-20 h-20 lg:w-24 lg:h-24 rounded-3xl bg-gradient-to-br from-blue-500 to-cyan-600 flex items-center justify-center text-4xl lg:text-5xl shadow-lg mb-4">🔍</div>
          <p class="font-black text-gray-900 text-xl lg:text-2xl">Gundua</p>
          <p class="text-sm lg:text-base text-gray-500 mt-1">Migahawa</p>
        </a>
      </div>
    </div>

    <!-- Active order -->
    {% if active_order %}
    <div class="mb-10">
      <h2 class="text-2xl lg:text-3xl font-black text-gray-900 mb-5">Oda Yako Hai</h2>
      <div class="bg-white rounded-3xl shadow-lg p-6 border-l-4 border-orange-500">
        <div class="flex items-center gap-2 mb-3">
          <div class="w-3 h-3 bg-green-500 rounded-full pulse-dot"></div>
          <span class="text-sm lg:text-base font-black text-green-700 uppercase tracking-wide">Live</span>
          <span class="text-sm text-gray-500 font-mono ml-auto">{{ active_order.order_number }}</span>
        </div>
        <h3 class="text-xl lg:text-2xl font-black text-gray-900 mb-1">
          {% if active_order.status == "SUBMITTED" %}Oda imepokelewa 🎉
          {% elif active_order.status == "ACCEPTED" %}Jikoni wamekubali ✅
          {% elif active_order.status == "PREPARING" %}Inapikwa 🍳
          {% elif active_order.status == "READY" %}Tayari! 🍽️
          {% else %}Inaendelea...{% endif %}
        </h3>
        <p class="text-base text-gray-500 mb-5">{{ active_order.restaurant.name }}</p>
        {% if active_order.session %}
        <a href="{% url 'order_track' session_token=active_order.session.id %}" class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-black py-3 rounded-xl text-center text-lg shadow transition">👁️ Fuatilia</a>
        {% endif %}
      </div>
    </div>
    {% endif %}

    <!-- Rewards -->
    {% if loyalty %}
    <div class="mb-10">
      <h2 class="text-2xl lg:text-3xl font-black text-gray-900 mb-5">Rewards Zako</h2>
      <div class="bg-gradient-to-br from-purple-600 via-purple-700 to-indigo-800 rounded-3xl shadow-xl p-6 lg:p-8 text-white relative overflow-hidden">
        <div class="absolute -top-10 -right-10 w-40 h-40 bg-white/10 rounded-full"></div>
        <div class="relative z-10">
          <div class="flex justify-between items-start mb-4">
            <div>
              <p class="text-purple-200 text-sm lg:text-base font-bold uppercase tracking-wider">Points Zako</p>
              <p class="text-5xl lg:text-7xl font-black mt-2">{{ loyalty.points_balance }}</p>
            </div>
            <div class="bg-white/20 rounded-full p-3"><span class="text-3xl lg:text-4xl">🎁</span></div>
          </div>
          {% if loyalty_next_at > 0 %}
          <div class="mb-5">
            <div class="flex justify-between text-sm lg:text-base text-purple-200 font-bold mb-2">
              <span>Reward ijayo</span>
              <span>{{ loyalty.points_balance }}/{{ loyalty_next_at }}</span>
            </div>
            <div class="h-3 bg-purple-900/40 rounded-full overflow-hidden">
              <div class="h-full bg-gradient-to-r from-yellow-400 to-orange-400 transition-all" style="width: {{ loyalty_progress_pct }}%"></div>
            </div>
            {% if points_remaining > 0 %}
            <p class="text-sm text-purple-200 mt-2">{{ points_remaining }} pts zaidi! 🎁</p>
            {% endif %}
          </div>
          {% endif %}
          <a href="{% url 'customer_app:rewards' %}" class="block w-full bg-white/20 hover:bg-white/30 backdrop-blur-sm py-3 rounded-xl text-center font-bold text-base lg:text-lg transition">Angalia Rewards →</a>
        </div>
      </div>
    </div>
    {% endif %}

    <!-- Restaurants with GPS -->
    <div id="restaurants" class="mb-10">
      <div class="flex items-center justify-between mb-5 flex-wrap gap-2">
        <h2 class="text-2xl lg:text-3xl font-black text-gray-900">Migahawa Karibu</h2>
        <div class="flex items-center gap-2">
          <button id="gpsBtn" onclick="requestGPS()" class="text-sm lg:text-base bg-orange-100 text-orange-700 font-bold px-3 py-2 rounded-full hover:bg-orange-200 transition flex items-center gap-1">📍 <span id="gpsStatus">Weka location</span></button>
          <label id="nearbyFilterWrap" class="hidden text-sm lg:text-base bg-orange-100 text-orange-700 font-bold px-3 py-2 rounded-full cursor-pointer hover:bg-orange-200 transition flex items-center gap-1">
            <input type="checkbox" id="nearbyFilter" class="w-3 h-3 text-orange-500 rounded"><span>Karibu nawe</span>
          </label>
        </div>
      </div>
      <div class="space-y-2 lg:grid lg:grid-cols-2 lg:gap-3 lg:space-y-0">
        {% for r in restaurants %}
        <a href="{% url 'customer_app:preorder_menu' restaurant_id=r.id %}" data-restaurant-id="{{ r.id }}" class="restaurant-card card-press card-hover flex items-center gap-3 bg-white rounded-2xl shadow-sm p-4 hover:shadow-md transition">
          <div class="w-14 h-14 rounded-xl bg-gradient-to-br from-orange-100 to-red-100 flex items-center justify-center text-2xl flex-shrink-0">🍽️</div>
          <div class="flex-1 min-w-0">
            <p class="font-black text-lg text-gray-900 truncate">{{ r.name }}</p>
            <p class="text-sm text-gray-500 truncate">{{ r.region }} • {{ r.get_category_display }}</p>
            <p class="distance-badge text-sm font-bold text-orange-600 mt-0.5 hidden"></p>
          </div>
          <span class="text-orange-500 text-2xl">→</span>
        </a>
        {% empty %}
        <p class="text-center text-gray-500 py-8 bg-white rounded-2xl lg:col-span-2 text-lg">Hakuna migahawa kwa sasa.</p>
        {% endfor %}
      </div>
    </div>

    <!-- Featured -->
    {% if featured_items %}
    <div class="mb-10">
      <div class="flex items-center justify-between mb-5">
        <h2 class="text-2xl lg:text-3xl font-black text-gray-900">🔥 Maarufu Leo</h2>
        <a href="{% url 'customer_app:explore' %}" class="text-sm lg:text-base text-orange-600 font-bold hover:underline">Zote →</a>
      </div>
      <div class="flex gap-3 overflow-x-auto hide-scrollbar pb-2 -mx-4 px-4 lg:grid lg:grid-cols-3 lg:gap-4 lg:overflow-visible lg:mx-0 lg:px-0 lg:pb-0">
        {% for item in featured_items %}
        <a href="{% url 'customer_app:preorder_menu' restaurant_id=item.restaurant.id %}" class="card-press card-hover min-w-[240px] w-64 lg:w-auto bg-white rounded-2xl shadow-md overflow-hidden flex-shrink-0 lg:flex-shrink">
          <div class="h-44 lg:h-52 bg-gray-100 relative">
            {% if item.image %}<img src="{{ item.image.url }}" class="w-full h-full object-cover" alt="{{ item.name_en }}">
            {% else %}<div class="w-full h-full flex items-center justify-center text-6xl bg-gradient-to-br from-orange-50 to-red-50">🍲</div>{% endif %}
            <div class="absolute top-3 right-3 bg-white/95 px-3 py-1 rounded-full shadow-md"><span class="text-sm font-black text-green-600">TZS {{ item.price|floatformat:0 }}</span></div>
          </div>
          <div class="p-3 lg:p-4">
            <p class="font-black text-lg text-gray-900 truncate">{{ item.name_en }}</p>
            <p class="text-sm text-gray-500 truncate mt-1">{{ item.restaurant.name }}</p>
          </div>
        </a>
        {% endfor %}
      </div>
    </div>
    {% endif %}

    <!-- Recent orders -->
    {% if recent_orders %}
    <div class="mb-10">
      <div class="flex items-center justify-between mb-5">
        <h2 class="text-2xl lg:text-3xl font-black text-gray-900">🔄 Agiza Tena</h2>
        <a href="{% url 'customer_app:my_orders' %}" class="text-sm lg:text-base text-orange-600 font-bold">Zote →</a>
      </div>
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-3 lg:gap-4">
        {% for order in recent_orders %}
        <div class="bg-white rounded-2xl shadow-md p-4 card-hover">
          <p class="font-black text-gray-900 text-base truncate">{{ order.restaurant.name }}</p>
          <p class="text-xs text-gray-400">{{ order.created_at|date:"d M Y" }}</p>
          <p class="text-lg font-black text-green-600 mt-2">TZS {{ order.total_amount|floatformat:0 }}</p>
          <form method="POST" action="{% url 'customer_app:reorder' order_id=order.id %}" class="mt-3">
            {% csrf_token %}
            <button type="submit" class="w-full bg-orange-50 hover:bg-orange-100 text-orange-700 font-bold py-2 rounded-lg text-sm transition">🔄 Reorder</button>
          </form>
        </div>
        {% endfor %}
      </div>
    </div>
    {% endif %}

    <p class="text-center text-sm text-gray-400 py-6">© 2026 MDS Restaurant Manager</p>
  </main>
</div>

<!-- Bottom nav (mobile) -->
<nav class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 z-30 shadow-2xl lg:hidden">
  <div class="max-w-2xl mx-auto flex justify-around py-2">
    <a href="{% url 'customer_app:dashboard' %}" class="flex flex-col items-center gap-1 text-orange-600"><span class="text-2xl">🏠</span><span class="text-xs font-bold">Nyumbani</span></a>
    <a href="{% url 'customer_app:explore' %}" class="flex flex-col items-center gap-1 text-gray-400"><span class="text-2xl">🔍</span><span class="text-xs font-bold">Gundua</span></a>
    <a href="{% url 'customer_app:my_orders' %}" class="flex flex-col items-center gap-1 text-gray-400 relative">
      <span class="text-2xl">📦</span><span class="text-xs font-bold">Oda</span>
      {% if active_count %}<span class="absolute -top-1 right-2 bg-red-500 text-white text-[10px] font-bold w-5 h-5 rounded-full flex items-center justify-center">{{ active_count }}</span>{% endif %}
    </a>
    <a href="{% url 'customer_app:settings' %}" class="flex flex-col items-center gap-1 text-gray-400"><span class="text-2xl">⚙️</span><span class="text-xs font-bold">Settings</span></a>
  </div>
</nav>

<!-- GPS JS -->
<script>
const RESTAURANTS_GEO = {{ restaurants_geo|safe }};
let userLocation = null;

function haversine(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
            Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
            Math.sin(dLon/2) * Math.sin(dLon/2);
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
}

function requestGPS() {
  const btn = document.getElementById("gpsBtn");
  const status = document.getElementById("gpsStatus");
  if (!navigator.geolocation) { alert("Browser yako haiungi mkono GPS."); return; }
  status.textContent = "Inatafuta...";
  btn.disabled = true;
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      userLocation = { lat: pos.coords.latitude, lng: pos.coords.longitude };
      status.textContent = "Imepatikana ✓";
      btn.classList.remove("bg-orange-100", "text-orange-700");
      btn.classList.add("bg-green-100", "text-green-700");
      document.getElementById("nearbyFilterWrap").classList.remove("hidden");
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
    card.style.opacity = "";
    const inRadius = rest.delivery_enabled && dist <= rest.radius_km;
    if (rest.delivery_enabled) {
      if (inRadius) {
        const fee = rest.delivery_fee > 0 ? `TZS ${rest.delivery_fee.toLocaleString()}` : "BURE";
        badge.innerHTML = `📍 ${dist.toFixed(1)} km · 🛵 ${fee}`;
        badge.className = "distance-badge text-sm font-bold text-green-600 mt-0.5";
        card.dataset.nearby = "1";
      } else {
        badge.innerHTML = `📍 ${dist.toFixed(1)} km · ❌ Nje ya delivery area`;
        badge.className = "distance-badge text-sm font-bold text-red-500 mt-0.5";
        card.style.opacity = "0.65";
        card.dataset.nearby = "0";
      }
    } else {
      badge.innerHTML = `📍 ${dist.toFixed(1)} km`;
      badge.className = "distance-badge text-sm font-bold text-gray-500 mt-0.5";
      card.dataset.nearby = dist <= 10 ? "1" : "0";
    }
  });
  applyNearbyFilter();
  const container = document.querySelector("#restaurants .space-y-2") || document.querySelector("#restaurants .lg\\:grid");
  if (container) {
    const cards = Array.from(container.querySelectorAll(".restaurant-card"));
    cards.sort((a, b) => {
      const ra = RESTAURANTS_GEO.find(r => r.id === a.dataset.restaurantId) || {};
      const rb = RESTAURANTS_GEO.find(r => r.id === b.dataset.restaurantId) || {};
      const da = (ra.lat && ra.lng) ? haversine(userLocation.lat, userLocation.lng, ra.lat, ra.lng) : 9999;
      const db = (rb.lat && rb.lng) ? haversine(userLocation.lat, userLocation.lng, rb.lat, rb.lng) : 9999;
      return da - db;
    });
    cards.forEach(c => container.appendChild(c));
  }
}

function applyNearbyFilter() {
  const on = document.getElementById("nearbyFilter")?.checked;
  document.querySelectorAll(".restaurant-card").forEach(c => {
    c.style.display = on && c.dataset.nearby !== "1" ? "none" : "";
  });
}
document.getElementById("nearbyFilter")?.addEventListener("change", applyNearbyFilter);

// Auto-trigger GPS kama ?gps=1
if (new URLSearchParams(location.search).get("gps") === "1") {
  setTimeout(requestGPS, 400);
}
</script>
</body>
</html>
'''
p.write_text(dashboard, encoding="utf-8")
print("[OK] dashboard.html imeredesign")

# ═══════════════════════════════════════════════════════════════
# 3. settings.html — new page
# ═══════════════════════════════════════════════════════════════
p = Path("templates/core/customer_app/settings.html")
settings = '''{% load static %}<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316">
<title>Settings — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
  body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; -webkit-tap-highlight-color: transparent; }
</style>
</head>
<body class="pb-24 lg:pb-8">

{% include "core/customer_app/partials/_sidebar.html" %}

<div class="main-wrapper min-h-screen">
  <div class="lg:hidden sticky top-0 z-30 bg-white/95 backdrop-blur-sm border-b border-gray-100 px-4 py-3 flex items-center gap-3">
    <button onclick="openMobileSidebar()" class="p-2 rounded-lg hover:bg-gray-100">
      <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/>
      </svg>
    </button>
    <span class="font-black text-lg">MDS App</span>
  </div>

  <section class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 text-white px-5 lg:px-10 pt-8 lg:pt-14 pb-12 lg:pb-16 rounded-b-[2.5rem] lg:rounded-b-none shadow-xl relative overflow-hidden">
    <div class="absolute -top-10 -right-10 w-40 h-40 bg-white/10 rounded-full"></div>
    <div class="relative z-10 max-w-3xl">
      <a href="{% url 'customer_app:dashboard' %}" class="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm px-3 py-2 rounded-full mb-3 hover:bg-white/30 transition">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg>
        <span class="text-sm font-bold">Nyumbani</span>
      </a>
      <h1 class="text-4xl lg:text-6xl font-black leading-tight">⚙️ Settings</h1>
      <p class="text-orange-100 text-lg lg:text-xl font-medium mt-2">Karibu, {{ preference.full_name }}</p>
    </div>
  </section>

  <main class="max-w-3xl mx-auto px-4 lg:px-10 -mt-6 lg:-mt-8 relative z-10 pb-8">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl bg-white shadow-md border-l-4 mb-4 {% if m.tags == 'error' %}border-red-500 text-red-800{% else %}border-green-500 text-green-800{% endif %} text-sm font-medium">{{ m }}</div>
    {% endfor %}{% endif %}

    <!-- FORM 1: Schedule -->
    <form method="POST" class="bg-white rounded-3xl shadow-lg p-6 lg:p-8 mb-6">
      {% csrf_token %}
      <input type="hidden" name="form_type" value="schedule">
      <h2 class="text-2xl lg:text-3xl font-black text-gray-900 mb-2">🍽️ Ratiba ya Kula</h2>
      <p class="text-base text-gray-500 mb-5">Tueleze unapenda kula lini na bajeti yako ya kila siku</p>

      <label class="block text-base font-bold text-gray-700 mb-2">Mlo unaopendelea</label>
      <select name="preferred_meal_type" class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium mb-4">
        <option value="BREAKFAST" {% if preference.preferred_meal_type == 'BREAKFAST' %}selected{% endif %}>🌅 Kifungua kinywa</option>
        <option value="LUNCH" {% if preference.preferred_meal_type == 'LUNCH' %}selected{% endif %}>☀️ Chakula cha mchana</option>
        <option value="DINNER" {% if preference.preferred_meal_type == 'DINNER' %}selected{% endif %}>🌙 Chakula cha jioni</option>
      </select>

      <label class="block text-base font-bold text-gray-700 mb-2">Muda wa kula</label>
      <input type="time" name="preferred_eat_time" value="{{ preference.preferred_eat_time|time:'H:i' }}" class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium mb-4">

      <label class="block text-base font-bold text-gray-700 mb-2">Bajeti ya kila siku (TZS)</label>
      <input type="number" name="daily_budget" value="{{ preference.daily_budget|floatformat:0 }}" placeholder="5000" min="0" class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium mb-5">

      <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white font-black py-4 rounded-xl text-lg shadow-lg transition">💾 Hifadhi Ratiba</button>
    </form>

    <!-- FORM 2: Account -->
    <form method="POST" class="bg-white rounded-3xl shadow-lg p-6 lg:p-8 mb-6">
      {% csrf_token %}
      <input type="hidden" name="form_type" value="account">
      <h2 class="text-2xl lg:text-3xl font-black text-gray-900 mb-2">👤 Akaunti</h2>
      <p class="text-base text-gray-500 mb-5">Badilisha taarifa zako za msingi</p>

      <label class="block text-base font-bold text-gray-700 mb-2">Jina kamili</label>
      <input type="text" name="full_name" value="{{ preference.full_name }}" required class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium mb-4">

      <label class="block text-base font-bold text-gray-700 mb-2">Namba ya simu</label>
      <input type="tel" name="phone" value="{{ preference.phone }}" placeholder="+255..." class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium mb-4">

      <label class="block text-base font-bold text-gray-700 mb-2">Lugha</label>
      <select name="language" class="w-full border-2 border-gray-200 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 text-base font-medium mb-5">
        <option value="sw" {% if preference.language == 'sw' %}selected{% endif %}>🇹🇿 Kiswahili</option>
        <option value="en" {% if preference.language == 'en' %}selected{% endif %}>🇬🇧 English</option>
      </select>

      <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white font-black py-4 rounded-xl text-lg shadow-lg transition">💾 Hifadhi Akaunti</button>
    </form>

    <p class="text-center text-sm text-gray-400 py-4">© 2026 MDS Restaurant Manager</p>
  </main>
</div>

<nav class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 z-30 shadow-2xl lg:hidden">
  <div class="max-w-2xl mx-auto flex justify-around py-2">
    <a href="{% url 'customer_app:dashboard' %}" class="flex flex-col items-center gap-1 text-gray-400"><span class="text-2xl">🏠</span><span class="text-xs font-bold">Nyumbani</span></a>
    <a href="{% url 'customer_app:explore' %}" class="flex flex-col items-center gap-1 text-gray-400"><span class="text-2xl">🔍</span><span class="text-xs font-bold">Gundua</span></a>
    <a href="{% url 'customer_app:my_orders' %}" class="flex flex-col items-center gap-1 text-gray-400"><span class="text-2xl">📦</span><span class="text-xs font-bold">Oda</span></a>
    <a href="{% url 'customer_app:settings' %}" class="flex flex-col items-center gap-1 text-orange-600"><span class="text-2xl">⚙️</span><span class="text-xs font-bold">Settings</span></a>
  </div>
</nav>

</body>
</html>
'''
p.write_text(settings, encoding="utf-8")
print("[OK] settings.html imeundwa")

# ═══════════════════════════════════════════════════════════════
# 4. scan_qr.html — add auto-start
# ═══════════════════════════════════════════════════════════════
p = Path("templates/core/customer_app/scan_qr.html")
backup(p)
c = p.read_text(encoding="utf-8")

if "auto=1" in c or "URLSearchParams" in c and "auto" in c:
    print("[SKIP] scan_qr auto-start tayari ipo")
else:
    auto_script = '''
<script>
  // Auto-start camera kama ?auto=1
  document.addEventListener("DOMContentLoaded", () => {
    if (new URLSearchParams(location.search).get("auto") === "1") {
      setTimeout(() => {
        if (typeof startScan === "function") startScan();
      }, 300);
    }
  });
</script>
</body>'''
    if "</body>" in c:
        c = c.replace("</body>", auto_script, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] scan_qr.html: auto-start imeongezwa")

print("\n[OK] Frontend changes complete")
