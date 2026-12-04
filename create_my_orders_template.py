from pathlib import Path

p = Path("templates/core/customer_app/my_orders.html")
p.parent.mkdir(parents=True, exist_ok=True)

template = """{% load static %}<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316">
<title>Oda Zangu — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
  body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; -webkit-tap-highlight-color: transparent; }
  .card-press { transition: transform 0.15s ease; }
  .card-press:active { transform: scale(0.98); }
</style>
</head>
<body class="pb-24 lg:pb-10">

<header class="bg-gradient-to-br from-orange-500 to-red-600 text-white px-5 lg:px-8 pt-6 pb-8 rounded-b-3xl shadow-lg">
  <div class="max-w-2xl lg:max-w-5xl mx-auto">
    <div class="flex items-center justify-between mb-3">
      <a href="{% url 'customer_app:dashboard' %}" class="bg-white/20 backdrop-blur-sm p-2 rounded-full hover:bg-white/30 transition">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
        </svg>
      </a>
      <span class="text-xs font-bold text-orange-100 uppercase tracking-wider">MDS App</span>
    </div>
    <h1 class="text-2xl lg:text-3xl font-black">📋 Oda Zangu</h1>
    <p class="text-sm text-orange-100 mt-1">{{ greeting }}, oda zako zote hapa.</p>
  </div>
</header>

<main class="max-w-2xl lg:max-w-5xl mx-auto -mt-6 px-4 lg:px-8 relative z-10">

  {% if messages %}{% for m in messages %}
  <div class="p-3 rounded-xl bg-white shadow border-l-4 {% if m.tags == 'error' %}border-red-500 text-red-800{% else %}border-green-500 text-green-800{% endif %} text-sm mb-3">{{ m }}</div>
  {% endfor %}{% endif %}

  <!-- FILTER TABS -->
  <div class="bg-white rounded-2xl shadow-md p-2 mb-5 flex gap-1 overflow-x-auto hide-scrollbar">
    <a href="?status=all" class="flex-1 text-center text-xs lg:text-sm font-bold py-2 px-3 rounded-xl whitespace-nowrap transition
        {% if status_filter == 'all' %}bg-orange-500 text-white shadow{% else %}text-gray-600 hover:bg-orange-50{% endif %}">
      Zote <span class="ml-1 opacity-75">({{ counts.all }})</span>
    </a>
    <a href="?status=active" class="flex-1 text-center text-xs lg:text-sm font-bold py-2 px-3 rounded-xl whitespace-nowrap transition
        {% if status_filter == 'active' %}bg-orange-500 text-white shadow{% else %}text-gray-600 hover:bg-orange-50{% endif %}">
      Hai <span class="ml-1 opacity-75">({{ counts.active }})</span>
    </a>
    <a href="?status=completed" class="flex-1 text-center text-xs lg:text-sm font-bold py-2 px-3 rounded-xl whitespace-nowrap transition
        {% if status_filter == 'completed' %}bg-orange-500 text-white shadow{% else %}text-gray-600 hover:bg-orange-50{% endif %}">
      Zilizokamilika <span class="ml-1 opacity-75">({{ counts.completed }})</span>
    </a>
    <a href="?status=cancelled" class="flex-1 text-center text-xs lg:text-sm font-bold py-2 px-3 rounded-xl whitespace-nowrap transition
        {% if status_filter == 'cancelled' %}bg-orange-500 text-white shadow{% else %}text-gray-600 hover:bg-orange-50{% endif %}">
      Zilizokatwa <span class="ml-1 opacity-75">({{ counts.cancelled }})</span>
    </a>
  </div>

  {% if page_obj.object_list %}
  <!-- ORDERS GRID -->
  <div class="grid grid-cols-1 lg:grid-cols-2 gap-3 lg:gap-4">
    {% for o in page_obj %}
    <div class="bg-white rounded-2xl shadow-sm p-4 card-press border border-gray-100">
      <div class="flex justify-between items-start mb-2">
        <div class="min-w-0 flex-1">
          <p class="font-extrabold text-gray-900 truncate">{{ o.restaurant.name }}</p>
          <p class="text-[11px] text-gray-400 font-mono">{{ o.order_number }}</p>
        </div>
        <!-- Status badge -->
        {% if o.status == "SUBMITTED" %}
          <span class="text-[10px] font-bold px-2 py-1 rounded-full bg-blue-100 text-blue-700 whitespace-nowrap">Imepelekwa</span>
        {% elif o.status == "ACCEPTED" %}
          <span class="text-[10px] font-bold px-2 py-1 rounded-full bg-indigo-100 text-indigo-700 whitespace-nowrap">Imekubaliwa</span>
        {% elif o.status == "PREPARING" %}
          <span class="text-[10px] font-bold px-2 py-1 rounded-full bg-orange-100 text-orange-700 whitespace-nowrap">Inapikwa</span>
        {% elif o.status == "READY" %}
          <span class="text-[10px] font-bold px-2 py-1 rounded-full bg-yellow-100 text-yellow-700 whitespace-nowrap">Tayari</span>
        {% elif o.status == "COMPLETED" or o.status == "SERVED" or o.status == "DELIVERED" %}
          <span class="text-[10px] font-bold px-2 py-1 rounded-full bg-green-100 text-green-700 whitespace-nowrap">Imekamilika</span>
        {% elif o.status == "CANCELLED" or o.status == "REJECTED" %}
          <span class="text-[10px] font-bold px-2 py-1 rounded-full bg-red-100 text-red-700 whitespace-nowrap">Imekatwa</span>
        {% else %}
          <span class="text-[10px] font-bold px-2 py-1 rounded-full bg-gray-100 text-gray-600 whitespace-nowrap">{{ o.status }}</span>
        {% endif %}
      </div>

      <p class="text-xs text-gray-500 mb-2">{{ o.created_at|date:"d M Y, H:i" }}</p>

      <div class="border-t border-dashed border-gray-200 pt-2 mb-3">
        {% for item in o.items.all|slice:":3" %}
        <p class="text-xs text-gray-600 truncate">• {{ item.quantity }}× {{ item.name_snapshot }}</p>
        {% endfor %}
        {% if o.items.count > 3 %}
        <p class="text-[10px] text-gray-400 mt-1">+{{ o.items.count|add:"-3" }} zaidi</p>
        {% endif %}
      </div>

      <div class="flex justify-between items-center">
        <span class="text-sm font-black text-gray-900">TZS {{ o.total_amount|floatformat:0 }}</span>
        <div class="flex gap-1">
          {% if o.status == "SUBMITTED" or o.status == "ACCEPTED" or o.status == "PREPARING" or o.status == "READY" %}
            {% if o.session %}
            <a href="{% url 'order_track' session_token=o.session.id %}"
               class="text-xs font-bold bg-orange-500 hover:bg-orange-600 text-white px-3 py-1.5 rounded-lg transition">
              Fuatilia
            </a>
            {% endif %}
          {% else %}
            <form method="POST" action="{% url 'customer_app:reorder' order_id=o.id %}">
              {% csrf_token %}
              <button type="submit" class="text-xs font-bold bg-orange-50 hover:bg-orange-100 text-orange-700 px-3 py-1.5 rounded-lg transition">
                🔄 Reorder
              </button>
            </form>
          {% endif %}
        </div>
      </div>
    </div>
    {% endfor %}
  </div>

  <!-- PAGINATION -->
  {% if page_obj.has_other_pages %}
  <div class="flex justify-center items-center gap-2 mt-6">
    {% if page_obj.has_previous %}
    <a href="?status={{ status_filter }}&page={{ page_obj.previous_page_number }}"
       class="bg-white shadow-sm px-4 py-2 rounded-xl text-sm font-bold text-gray-700 hover:bg-gray-50 transition">
      ← Nyuma
    </a>
    {% endif %}
    <span class="text-sm text-gray-600 font-bold px-4">
      {{ page_obj.number }} / {{ page_obj.paginator.num_pages }}
    </span>
    {% if page_obj.has_next %}
    <a href="?status={{ status_filter }}&page={{ page_obj.next_page_number }}"
       class="bg-white shadow-sm px-4 py-2 rounded-xl text-sm font-bold text-gray-700 hover:bg-gray-50 transition">
      Mbele →
    </a>
    {% endif %}
  </div>
  {% endif %}

  {% else %}
  <!-- EMPTY STATE -->
  <div class="bg-white rounded-2xl shadow-sm p-10 text-center">
    <div class="text-6xl mb-3">📭</div>
    <p class="text-lg font-extrabold text-gray-900 mb-1">Hakuna oda {{ status_filter|slice:":0" }}{% if status_filter != 'all' %}za aina hii{% endif %}</p>
    <p class="text-sm text-gray-500 mb-4">
      {% if status_filter == 'all' %}Anza kuagiza leo!{% else %}Jaribu filter nyingine.{% endif %}
    </p>
    <a href="{% url 'customer_app:dashboard' %}"
       class="inline-block bg-orange-500 hover:bg-orange-600 text-white font-bold px-5 py-2.5 rounded-xl transition">
      🏠 Rudi Nyumbani
    </a>
  </div>
  {% endif %}

</main>

<!-- BOTTOM NAV (mobile) -->
<nav class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 z-50 shadow-2xl lg:hidden">
  <div class="max-w-2xl mx-auto flex justify-around py-2">
    <a href="{% url 'customer_app:dashboard' %}" class="flex flex-col items-center gap-1 text-gray-400 hover:text-orange-600 transition">
      <span class="text-xl">🏠</span><span class="text-[10px] font-bold">Nyumbani</span>
    </a>
    <a href="{% url 'customer_app:explore' %}" class="flex flex-col items-center gap-1 text-gray-400 hover:text-orange-600 transition">
      <span class="text-xl">🔍</span><span class="text-[10px] font-bold">Gundua</span>
    </a>
    <a href="{% url 'customer_app:my_orders' %}" class="flex flex-col items-center gap-1 text-orange-600">
      <span class="text-xl">📋</span><span class="text-[10px] font-bold">Oda</span>
      {% if active_count %}<span class="absolute -top-1 right-2 bg-red-500 text-white text-[9px] font-bold w-4 h-4 rounded-full flex items-center justify-center">{{ active_count }}</span>{% endif %}
    </a>
    <a href="{% url 'customer_app:app_home' %}" class="flex flex-col items-center gap-1 text-gray-400 hover:text-orange-600 transition">
      <span class="text-xl">👤</span><span class="text-[10px] font-bold">Wasifu</span>
    </a>
  </div>
</nav>

<style>.hide-scrollbar::-webkit-scrollbar { display: none; } .hide-scrollbar { scrollbar-width: none; }</style>
</body>
</html>
"""

p.write_text(template, encoding="utf-8")
print(f"[OK] Template imeundwa: {p}")
