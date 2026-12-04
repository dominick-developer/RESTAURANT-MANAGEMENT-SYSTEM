from pathlib import Path
from datetime import datetime

p = Path("templates/core/customer_app/dashboard.html")

if p.exists():
    backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[OK] Backup: {backup.name}")

template = '''{% load static %}
<!DOCTYPE html>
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
    /* Desktop hover lift */
    @media (min-width: 1024px) {
        .card-hover:hover { transform: translateY(-2px); box-shadow: 0 12px 24px -8px rgba(0,0,0,0.12); }
        .card-hover { transition: transform 0.2s ease, box-shadow 0.2s ease; }
    }
</style>
</head>
<body class="pb-24 lg:pb-8">

<!-- ═══ WELCOME HEADER ═══ -->
<header class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 text-white px-5 lg:px-8 pt-8 pb-16 lg:pb-20 rounded-b-[2.5rem] shadow-xl relative overflow-hidden">
    <div class="absolute -top-10 -right-10 w-40 h-40 bg-white/10 rounded-full"></div>
    <div class="absolute -bottom-8 -left-8 w-32 h-32 bg-white/10 rounded-full"></div>

    <div class="max-w-2xl lg:max-w-7xl mx-auto relative z-10">
        <div class="flex justify-between items-center mb-5 lg:mb-8">
            <div class="flex items-center gap-3">
                <div class="w-12 h-12 lg:w-14 lg:h-14 rounded-full bg-white/20 backdrop-blur-sm flex items-center justify-center text-xl lg:text-2xl font-black border-2 border-white/30">
                    {{ preference.full_name|first|upper }}
                </div>
                <div>
                    <p class="text-orange-100 text-xs lg:text-sm font-medium">{{ greeting }},</p>
                    <h1 class="text-xl lg:text-3xl font-black leading-tight truncate max-w-[180px] lg:max-w-none">{{ preference.full_name }}</h1>
                </div>
            </div>
            <div class="flex gap-2">
                <a href="#" class="relative bg-white/20 backdrop-blur-sm p-2.5 rounded-full hover:bg-white/30 transition">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 17h5l-1.4-1.4A2 2 0 0118 14.2V11a6 6 0 10-12 0v3.2c0 .5-.2 1-.6 1.4L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"/>
                    </svg>
                    {% if unread_notifications %}
                    <span class="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
                    {% endif %}
                </a>
                <a href="{% url 'customer_app:app_home' %}" class="bg-white/20 backdrop-blur-sm p-2.5 rounded-full hover:bg-white/30 transition">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                    </svg>
                </a>
            </div>
        </div>

        <!-- Metrics (mobile: pills | desktop: inline row) -->
        <div class="flex gap-2 overflow-x-auto hide-scrollbar lg:gap-4">
            {% if loyalty %}
            <div class="bg-white/20 backdrop-blur-sm rounded-full px-3 py-1.5 lg:px-4 lg:py-2 flex items-center gap-1.5 text-xs lg:text-sm font-bold whitespace-nowrap">
                <span>⭐</span> <span>{{ loyalty.points_balance }} pts</span>
            </div>
            {% endif %}
            {% if active_count %}
            <div class="bg-white/20 backdrop-blur-sm rounded-full px-3 py-1.5 lg:px-4 lg:py-2 flex items-center gap-1.5 text-xs lg:text-sm font-bold whitespace-nowrap">
                <span>📋</span> <span>{{ active_count }} hai</span>
            </div>
            {% endif %}
            {% if total_spent %}
            <div class="bg-white/20 backdrop-blur-sm rounded-full px-3 py-1.5 lg:px-4 lg:py-2 flex items-center gap-1.5 text-xs lg:text-sm font-bold whitespace-nowrap">
                <span>💰</span> <span>TZS {{ total_spent|floatformat:0 }}</span>
            </div>
            {% endif %}
        </div>
    </div>
</header>

<!-- ═══ DESKTOP NAV (hidden on mobile) ═══ -->
<nav class="hidden lg:flex justify-center gap-2 bg-white border-b border-gray-200 shadow-sm sticky top-0 z-40">
    <div class="max-w-7xl mx-auto w-full flex justify-center gap-1 px-4">
        <a href="{% url 'customer_app:dashboard' %}" class="px-4 py-3 text-sm font-bold text-orange-600 border-b-2 border-orange-500">🏠 Nyumbani</a>
        <a href="{% url 'customer_app:explore' %}" class="px-4 py-3 text-sm font-bold text-gray-600 hover:text-orange-600 hover:bg-orange-50 transition rounded-t-lg">🔍 Gundua</a>
        <a href="{% url 'customer_app:my_orders' %}" class="px-4 py-3 text-sm font-bold text-gray-600 hover:text-orange-600 hover:bg-orange-50 transition rounded-t-lg relative">
            📋 Oda Zangu
            {% if active_count %}<span class="ml-1 bg-red-500 text-white text-[10px] font-bold px-1.5 py-0.5 rounded-full">{{ active_count }}</span>{% endif %}
        </a>
        <a href="{% url 'customer_app:favorites' %}" class="px-4 py-3 text-sm font-bold text-gray-600 hover:text-orange-600 hover:bg-orange-50 transition rounded-t-lg">❤️ Vipendwa</a>
        <a href="{% url 'customer_app:rewards' %}" class="px-4 py-3 text-sm font-bold text-gray-600 hover:text-orange-600 hover:bg-orange-50 transition rounded-t-lg">🎁 Rewards</a>
        <a href="{% url 'customer_app:support' %}" class="px-4 py-3 text-sm font-bold text-gray-600 hover:text-orange-600 hover:bg-orange-50 transition rounded-t-lg">💬 Msaada</a>
    </div>
</nav>

<!-- ═══ MAIN CONTENT ═══ -->
<main class="max-w-2xl lg:max-w-7xl mx-auto -mt-10 lg:-mt-12 px-4 lg:px-8 relative z-10">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl bg-white shadow-md border-l-4 {% if m.tags == 'error' %}border-red-500 text-red-800{% else %}border-green-500 text-green-800{% endif %} text-sm mb-4">
        {{ m }}
    </div>
    {% endfor %}{% endif %}

    <!-- 3-COL GRID on desktop, single column on mobile -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">

        <!-- ════════ LEFT COLUMN (2/3 on desktop) ════════ -->
        <div class="lg:col-span-2 space-y-6">

            <!-- 2 PRIMARY CTAs -->
            <div class="grid grid-cols-2 gap-3 lg:gap-4">
                <a href="{% url 'customer_app:scan_qr' %}" class="card-press card-hover bg-white rounded-2xl shadow-lg p-4 lg:p-6 flex flex-col items-center text-center hover:shadow-xl transition">
                    <div class="w-14 h-14 lg:w-16 lg:h-16 rounded-2xl bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white mb-2 shadow-lg">
                        <svg class="w-7 h-7 lg:w-8 lg:h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0h.01M5 8h2a1 1 0 001-1V5a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1zm14 0h2a1 1 0 001-1V5a1 1 0 00-1-1h-2a1 1 0 00-1 1v2a1 1 0 001 1zM5 20h2a1 1 0 001-1v-2a1 1 0 00-1-1H5a1 1 0 00-1 1v2a1 1 0 001 1z"/>
                        </svg>
                    </div>
                    <p class="font-extrabold text-gray-900 text-sm lg:text-lg">Scan QR</p>
                    <p class="text-[11px] lg:text-sm text-gray-500 leading-tight">Kula hapa mgahawani</p>
                </a>

                <a href="{% url 'customer_app:delivery_browse' %}" class="card-press card-hover bg-white rounded-2xl shadow-lg p-4 lg:p-6 flex flex-col items-center text-center hover:shadow-xl transition">
                    <div class="w-14 h-14 lg:w-16 lg:h-16 rounded-2xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-white mb-2 shadow-lg">
                        <svg class="w-7 h-7 lg:w-8 lg:h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/>
                        </svg>
                    </div>
                    <p class="font-extrabold text-gray-900 text-sm lg:text-lg">Order Delivery</p>
                    <p class="text-[11px] lg:text-sm text-gray-500 leading-tight">Agiza ukiwa nyumbani</p>
                </a>
            </div>

            <!-- ACTIVE ORDER -->
            {% if active_order %}
            <div class="bg-white rounded-3xl shadow-lg p-5 lg:p-6 border border-orange-100">
                <div class="flex items-center justify-between mb-3">
                    <div class="flex items-center gap-2">
                        <div class="w-2 h-2 bg-green-500 rounded-full pulse-dot"></div>
                        <span class="text-xs font-black text-green-700 uppercase tracking-wide">Live Order</span>
                    </div>
                    <span class="text-xs text-gray-500 font-mono">{{ active_order.order_number }}</span>
                </div>

                <h2 class="text-lg lg:text-xl font-extrabold text-gray-900 mb-1">
                    {% if active_order.status == "SUBMITTED" %}Oda imepokelewa 🎉
                    {% elif active_order.status == "ACCEPTED" %}Jikoni wamekubali ✅
                    {% elif active_order.status == "PREPARING" %}Inapikwa 🍳
                    {% elif active_order.status == "READY" %}Tayari! 🍽️
                    {% else %}Inaendelea...{% endif %}
                </h2>
                <p class="text-sm text-gray-500 mb-4">{{ active_order.restaurant.name }}{% if active_order.scheduled_for %} • {{ active_order.scheduled_for|date:"d M, H:i" }}{% endif %}</p>

                <div class="mb-3">
                    <div class="h-2 bg-gray-100 rounded-full overflow-hidden">
                        <div class="h-full bg-gradient-to-r from-orange-400 to-red-500 rounded-full transition-all duration-700" style="width: {{ active_order_progress }}%"></div>
                    </div>
                    <div class="flex justify-between text-[10px] text-gray-400 mt-1 font-bold">
                        <span>Imepokelewa</span>
                        <span>Inapikwa</span>
                        <span>Tayari</span>
                    </div>
                </div>

                {% if active_order.session %}
                <a href="{% url 'order_track' session_token=active_order.session.id %}"
                   class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3 rounded-xl text-center shadow transition">
                    👁️ Fuatilia Oda
                </a>
                {% endif %}
            </div>
            {% endif %}

            <!-- FEATURED FOOD -->
            {% if featured_items %}
            <div>
                <div class="flex items-center justify-between mb-3">
                    <h2 class="text-lg lg:text-xl font-extrabold text-gray-900">🔥 Maarufu Leo</h2>
                    <a href="{% url 'customer_app:explore' %}" class="text-xs lg:text-sm text-orange-600 font-bold hover:underline">Zote →</a>
                </div>
                <!-- Mobile: horizontal scroll | Desktop: 4-col grid -->
                <div class="flex gap-3 overflow-x-auto hide-scrollbar pb-2 -mx-4 px-4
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
                </div>
            </div>
            {% endif %}

            <!-- ORDER AGAIN -->
            {% if recent_orders %}
            <div>
                <h2 class="text-lg lg:text-xl font-extrabold text-gray-900 mb-3">🔄 Agiza Tena</h2>
                <div class="flex gap-3 overflow-x-auto hide-scrollbar pb-2 -mx-4 px-4
                            lg:grid lg:grid-cols-3 lg:gap-4 lg:overflow-visible lg:mx-0 lg:px-0 lg:pb-0">
                    {% for order in recent_orders %}
                    <div class="min-w-[260px] lg:min-w-0 bg-white rounded-2xl shadow-md p-4 flex-shrink-0 lg:flex-shrink card-hover">
                        <div class="flex justify-between items-start mb-2">
                            <div class="min-w-0 flex-1">
                                <p class="font-bold text-gray-900 text-sm truncate">{{ order.restaurant.name }}</p>
                                <p class="text-xs text-gray-400">{{ order.created_at|date:"d M Y" }}</p>
                            </div>
                            <span class="text-xs font-bold text-green-600 ml-2 whitespace-nowrap">TZS {{ order.total_amount|floatformat:0 }}</span>
                        </div>
                        <p class="text-xs text-gray-500 mb-3 line-clamp-2">
                            {% for item in order.items.all|slice:":2" %}{{ item.quantity }}× {{ item.name_snapshot }}{% if not forloop.last %}, {% endif %}{% endfor %}{% if order.items.count > 2 %} +{{ order.items.count|add:"-2" }} zaidi{% endif %}
                        </p>
                        <form method="POST" action="{% url 'customer_app:reorder' order_id=order.id %}">
                            {% csrf_token %}
                            <button type="submit" class="w-full bg-orange-50 hover:bg-orange-100 text-orange-700 font-bold py-2 rounded-lg text-sm transition">🔄 Reorder</button>
                        </form>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}

            <!-- FAVORITES -->
            {% if favorite_items %}
            <div>
                <div class="flex items-center justify-between mb-3">
                    <h2 class="text-lg lg:text-xl font-extrabold text-gray-900">❤️ Vipendwa Vyako</h2>
                    <a href="{% url 'customer_app:favorites' %}" class="text-xs lg:text-sm text-orange-600 font-bold hover:underline">Zote →</a>
                </div>
                <div class="grid grid-cols-2 lg:grid-cols-4 gap-3 lg:gap-4">
                    {% for fav in favorite_items %}
                    <div class="bg-white rounded-2xl shadow-sm overflow-hidden card-hover">
                        <div class="h-28 lg:h-32 bg-gray-100">
                            {% if fav.item__image %}
                            <img src="{{ fav.item__image }}" class="w-full h-full object-cover" alt="{{ fav.item__name_en }}">
                            {% else %}
                            <div class="w-full h-full flex items-center justify-center text-4xl bg-gradient-to-br from-orange-50 to-red-50">🍽️</div>
                            {% endif %}
                        </div>
                        <div class="p-3">
                            <p class="font-bold text-sm text-gray-900 truncate">{{ fav.item__name_en }}</p>
                            <p class="text-green-600 font-bold text-sm">TZS {{ fav.item__price|floatformat:0 }}</p>
                            <p class="text-[10px] text-gray-400 mt-0.5">Uliagiza mara {{ fav.count }}</p>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}

            <!-- RESTAURANTS -->
            <div id="restaurants">
                <div class="flex items-center justify-between mb-3">
                    <h2 class="text-lg lg:text-xl font-extrabold text-gray-900">🏪 Migahawa</h2>
                    <a href="{% url 'customer_app:explore' %}" class="text-xs lg:text-sm text-orange-600 font-bold hover:underline">Zote →</a>
                </div>
                <div class="space-y-2 lg:grid lg:grid-cols-2 lg:gap-3 lg:space-y-0">
                    {% for r in restaurants %}
                    <a href="{% url 'customer_app:preorder_menu' restaurant_id=r.id %}" class="card-press card-hover flex items-center gap-3 bg-white rounded-2xl shadow-sm p-3 hover:shadow-md transition">
                        <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-orange-100 to-red-100 flex items-center justify-center text-2xl flex-shrink-0">🍽️</div>
                        <div class="flex-1 min-w-0">
                            <p class="font-bold text-gray-900 truncate">{{ r.name }}</p>
                            <p class="text-xs text-gray-500 truncate">{{ r.region }} • {{ r.get_category_display }}</p>
                        </div>
                        <span class="text-orange-500 font-bold">→</span>
                    </a>
                    {% empty %}
                    <p class="text-center text-gray-500 py-6 bg-white rounded-2xl lg:col-span-2">Hakuna migahawa kwa sasa.</p>
                    {% endfor %}
                </div>
            </div>

            <!-- HISTORY -->
            {% if orders %}
            <div class="bg-white rounded-3xl shadow-sm p-5 lg:p-6">
                <div class="flex items-center justify-between mb-4">
                    <h2 class="text-lg lg:text-xl font-extrabold text-gray-900">📋 Historia</h2>
                    <a href="{% url 'customer_app:my_orders' %}" class="text-xs lg:text-sm text-orange-600 font-bold hover:underline">Zote →</a>
                </div>
                <div class="space-y-3">
                    {% for o in orders|slice:":5" %}
                    <div class="flex justify-between items-start pb-3 border-b border-gray-100 last:border-0 last:pb-0">
                        <div class="flex-1 min-w-0">
                            <p class="font-bold text-gray-900 text-sm truncate">{{ o.restaurant.name }}</p>
                            <p class="text-[10px] text-gray-500 font-mono">{{ o.order_number }}</p>
                            <p class="text-[10px] text-gray-400">{{ o.created_at|date:"d M Y, H:i" }}</p>
                        </div>
                        <div class="text-right ml-3">
                            <p class="font-bold text-gray-900 text-sm whitespace-nowrap">TZS {{ o.total_amount|floatformat:0 }}</p>
                            <span class="inline-block text-[9px] font-bold px-2 py-0.5 rounded-full mt-1
                                {% if o.payment_status == 'PAID' %}bg-green-100 text-green-700
                                {% elif o.payment_status == 'PENDING' %}bg-orange-100 text-orange-700
                                {% else %}bg-gray-100 text-gray-600{% endif %}">
                                {{ o.get_payment_status_display }}
                            </span>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}

        </div>

        <!-- ════════ RIGHT SIDEBAR (1/3 on desktop, flows below on mobile) ════════ -->
        <div class="lg:col-span-1 space-y-6 lg:sticky lg:top-20 lg:self-start">

            <!-- QUICK MODULES -->
            <div class="lg:bg-white lg:rounded-3xl lg:shadow-sm lg:p-4">
                <h3 class="hidden lg:block text-sm font-extrabold text-gray-700 uppercase tracking-wider mb-3 px-2">Vitendo vya Haraka</h3>
                <div class="grid grid-cols-4 lg:grid-cols-2 gap-2">
                    <a href="{% url 'customer_app:my_orders' %}" class="bg-white lg:bg-gray-50 rounded-xl shadow-sm lg:shadow-none p-3 flex flex-col items-center card-press lg:hover:bg-orange-50 transition">
                        <span class="text-2xl mb-1">📋</span>
                        <span class="text-[10px] lg:text-xs font-bold text-gray-700 text-center leading-tight">Oda Zangu</span>
                    </a>
                    <a href="{% url 'customer_app:favorites' %}" class="bg-white lg:bg-gray-50 rounded-xl shadow-sm lg:shadow-none p-3 flex flex-col items-center card-press lg:hover:bg-orange-50 transition">
                        <span class="text-2xl mb-1">❤️</span>
                        <span class="text-[10px] lg:text-xs font-bold text-gray-700 text-center leading-tight">Vipendwa</span>
                    </a>
                    <a href="{% url 'customer_app:rewards' %}" class="bg-white lg:bg-gray-50 rounded-xl shadow-sm lg:shadow-none p-3 flex flex-col items-center card-press lg:hover:bg-orange-50 transition">
                        <span class="text-2xl mb-1">🎁</span>
                        <span class="text-[10px] lg:text-xs font-bold text-gray-700 text-center leading-tight">Rewards</span>
                    </a>
                    <a href="{% url 'customer_app:support' %}" class="bg-white lg:bg-gray-50 rounded-xl shadow-sm lg:shadow-none p-3 flex flex-col items-center card-press lg:hover:bg-orange-50 transition">
                        <span class="text-2xl mb-1">💬</span>
                        <span class="text-[10px] lg:text-xs font-bold text-gray-700 text-center leading-tight">Msaada</span>
                    </a>
                </div>
            </div>

            <!-- LOYALTY WALLET -->
            {% if loyalty %}
            <div class="bg-gradient-to-br from-purple-600 via-purple-700 to-indigo-800 rounded-3xl shadow-xl p-6 text-white relative overflow-hidden card-hover">
                <div class="absolute -top-10 -right-10 w-40 h-40 bg-white/10 rounded-full"></div>
                <div class="relative z-10">
                    <div class="flex justify-between items-start mb-3">
                        <div>
                            <p class="text-purple-200 text-xs font-bold uppercase tracking-wider">Loyalty Wallet</p>
                            <p class="text-sm text-purple-100 mt-1">Points zako</p>
                        </div>
                        <div class="bg-white/20 rounded-full p-2"><span class="text-2xl">⭐</span></div>
                    </div>

                    <div class="mb-4">
                        <span class="text-5xl font-black">{{ loyalty.points_balance }}</span>
                        <span class="text-lg text-purple-200 font-bold ml-1">pts</span>
                    </div>

                    {% if loyalty_next_at > 0 %}
                    <div class="mb-4">
                        <div class="flex justify-between text-xs text-purple-200 font-bold mb-1">
                            <span>Reward ijayo</span>
                            <span>{{ loyalty.points_balance }} / {{ loyalty_next_at }}</span>
                        </div>
                        <div class="h-2 bg-purple-900/40 rounded-full overflow-hidden">
                            <div class="h-full bg-gradient-to-r from-yellow-400 to-orange-400 rounded-full transition-all" style="width: {{ loyalty_progress_pct }}%"></div>
                        </div>
                        {% if points_remaining > 0 %}
                        <p class="text-xs text-purple-200 mt-1.5">{{ points_remaining }} points zaidi kwa reward! 🎁</p>
                        {% else %}
                        <p class="text-xs text-yellow-200 mt-1.5 font-bold">🎉 Umefikia reward!</p>
                        {% endif %}
                    </div>
                    {% endif %}

                    <div class="bg-white/10 rounded-xl p-3 backdrop-blur-sm">
                        <p class="text-xs text-purple-100">Share & Earn</p>
                        <div class="flex items-center justify-between mt-1">
                            <p class="font-mono font-bold text-sm">{{ referral_code }}</p>
                            <button onclick="copyReferral('{{ referral_code }}')" class="text-xs bg-white/20 hover:bg-white/30 px-3 py-1 rounded-lg transition">Copy</button>
                        </div>
                    </div>
                </div>
            </div>
            {% endif %}

            <!-- PROFILE SUMMARY (desktop only) -->
            <div class="hidden lg:block bg-white rounded-3xl shadow-sm p-5">
                <h3 class="text-sm font-extrabold text-gray-700 uppercase tracking-wider mb-3">Wasifu</h3>
                <div class="space-y-2 text-sm">
                    <div class="flex justify-between">
                        <span class="text-gray-500">Simu</span>
                        <span class="font-bold text-gray-900">{{ preference.phone|default:"—" }}</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-500">Mlo</span>
                        <span class="font-bold text-gray-900">{{ preference.get_preferred_meal_type_display }}</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-500">Muda</span>
                        <span class="font-bold text-gray-900">{{ preference.preferred_eat_time|time:"H:i"|default:"—" }}</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-500">Lugha</span>
                        <span class="font-bold text-gray-900">{{ preference.get_language_display }}</span>
                    </div>
                </div>
                <a href="{% url 'customer_app:app_home' %}" class="block w-full mt-4 bg-orange-50 hover:bg-orange-100 text-orange-700 font-bold py-2 rounded-xl text-center text-sm transition">
                    Badilisha →
                </a>
            </div>

        </div>

    </div>

    <p class="text-center text-[11px] text-gray-400 pt-4 pb-4">© 2026 MDS Restaurant Manager</p>
</main>

<!-- ═══ BOTTOM NAV (mobile only) ═══ -->
<nav class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 z-50 shadow-2xl lg:hidden">
    <div class="max-w-2xl mx-auto flex justify-around py-2">
        <a href="{% url 'customer_app:dashboard' %}" class="flex flex-col items-center gap-1 text-orange-600">
            <span class="text-xl">🏠</span>
            <span class="text-[10px] font-bold">Nyumbani</span>
        </a>
        <a href="{% url 'customer_app:explore' %}" class="flex flex-col items-center gap-1 text-gray-400 hover:text-orange-600 transition">
            <span class="text-xl">🔍</span>
            <span class="text-[10px] font-bold">Gundua</span>
        </a>
        <a href="{% url 'customer_app:my_orders' %}" class="flex flex-col items-center gap-1 text-gray-400 hover:text-orange-600 transition relative">
            <span class="text-xl">📋</span>
            <span class="text-[10px] font-bold">Oda</span>
            {% if active_count %}<span class="absolute -top-1 right-2 bg-red-500 text-white text-[9px] font-bold w-4 h-4 rounded-full flex items-center justify-center">{{ active_count }}</span>{% endif %}
        </a>
        <a href="{% url 'customer_app:app_home' %}" class="flex flex-col items-center gap-1 text-gray-400 hover:text-orange-600 transition">
            <span class="text-xl">👤</span>
            <span class="text-[10px] font-bold">Wasifu</span>
        </a>
    </div>
</nav>

<script>
    function copyReferral(code) {
        navigator.clipboard.writeText(code).then(() => {
            const t = document.createElement('div');
            t.className = 'fixed top-4 left-1/2 -translate-x-1/2 bg-green-600 text-white px-4 py-2 rounded-lg shadow-lg text-sm font-bold z-50';
            t.textContent = '✅ Code imenakiliwa: ' + code;
            document.body.appendChild(t);
            setTimeout(() => t.remove(), 2000);
        });
    }
</script>
</body>
</html>'''

p.write_text(template, encoding="utf-8")
print("[OK] Dashboard template imeandikwa (responsive: mobile single-col + desktop 3-col)")
