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
<title>Nyumbani - MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }
    .hide-scrollbar::-webkit-scrollbar { display: none; }
    .hide-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
    @keyframes pulse-dot {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }
    .pulse-dot { animation: pulse-dot 1.5s ease-in-out infinite; }
</style>
</head>
<body class="pb-24">

<!-- HEADER HERO -->
<header class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 text-white pt-8 pb-20 px-6 rounded-b-[2.5rem] shadow-xl relative overflow-hidden">
    <div class="absolute -top-10 -right-10 w-40 h-40 bg-white/10 rounded-full"></div>
    <div class="absolute -bottom-8 -left-8 w-32 h-32 bg-white/10 rounded-full"></div>

    <div class="max-w-2xl mx-auto relative z-10">
        <div class="flex justify-between items-start mb-4">
            <div>
                <p class="text-orange-100 text-sm font-medium">{{ greeting }},</p>
                <h1 class="text-3xl font-black leading-tight">{{ preference.full_name }}</h1>
            </div>
            <a href="{% url 'customer_app:app_home' %}" class="bg-white/20 backdrop-blur-sm p-2.5 rounded-full hover:bg-white/30 transition">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                </svg>
            </a>
        </div>

        <div class="flex gap-2 overflow-x-auto hide-scrollbar">
            {% if loyalty %}
            <div class="bg-white/20 backdrop-blur-sm rounded-full px-3 py-1.5 flex items-center gap-1.5 text-xs font-bold whitespace-nowrap">
                <span>⭐</span> <span>{{ loyalty.points_balance }} pts</span>
            </div>
            {% endif %}
            <div class="bg-white/20 backdrop-blur-sm rounded-full px-3 py-1.5 flex items-center gap-1.5 text-xs font-bold whitespace-nowrap">
                <span>🕐</span> <span>{{ preference.preferred_eat_time|time:"H:i"|default:"--" }}</span>
            </div>
            {% if total_spent %}
            <div class="bg-white/20 backdrop-blur-sm rounded-full px-3 py-1.5 flex items-center gap-1.5 text-xs font-bold whitespace-nowrap">
                <span>💰</span> <span>TZS {{ total_spent|floatformat:0 }}</span>
            </div>
            {% endif %}
        </div>
    </div>
</header>

<main class="max-w-2xl mx-auto -mt-12 px-4 space-y-5 relative z-10">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl bg-white shadow-md border-l-4 {% if m.tags == 'error' %}border-red-500 text-red-800{% else %}border-green-500 text-green-800{% endif %} text-sm">
        {{ m }}
    </div>
    {% endfor %}{% endif %}

    <!-- ZONE 1: LIVE STATUS -->
    {% if active_order %}
    <div class="bg-white rounded-3xl shadow-lg p-5 border border-orange-100">
        <div class="flex items-center justify-between mb-3">
            <div class="flex items-center gap-2">
                <div class="w-2 h-2 bg-green-500 rounded-full pulse-dot"></div>
                <span class="text-xs font-black text-green-700 uppercase tracking-wide">Live</span>
            </div>
            <span class="text-xs text-gray-500 font-mono">{{ active_order.order_number }}</span>
        </div>

        <h2 class="text-lg font-extrabold text-gray-900 mb-1">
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
        {% else %}
        <div class="text-center text-sm text-gray-500 py-2 bg-gray-50 rounded-xl">
            Tutakujulisha oda yako inapokaribia kuwa tayari
        </div>
        {% endif %}
    </div>
    {% else %}
    <div class="bg-gradient-to-br from-orange-500 to-red-600 rounded-3xl shadow-xl p-6 text-white relative overflow-hidden">
        <div class="absolute -top-8 -right-8 w-32 h-32 bg-white/10 rounded-full"></div>
        <div class="relative z-10">
            <p class="text-orange-100 text-sm mb-1">Unasikia njaa?</p>
            <h2 class="text-2xl font-black mb-4 leading-tight">Agiza chakula chako<br>sasa hivi! 🍔</h2>
            <a href="#restaurants" class="inline-block bg-white text-orange-600 font-extrabold py-3 px-6 rounded-xl shadow-lg hover:bg-orange-50 transition">
                Chagua Mgahawa →
            </a>
        </div>
    </div>
    {% endif %}

    <!-- ZONE 2A: ORDER AGAIN -->
    {% if recent_orders %}
    <div>
        <h2 class="text-lg font-extrabold text-gray-900 mb-3">🔄 Agiza Tena</h2>
        <div class="flex gap-3 overflow-x-auto hide-scrollbar pb-2 -mx-4 px-4">
            {% for order in recent_orders %}
            <div class="min-w-[260px] bg-white rounded-2xl shadow-md p-4 flex-shrink-0">
                <div class="flex justify-between items-start mb-2">
                    <div class="min-w-0 flex-1">
                        <p class="font-bold text-gray-900 text-sm truncate">{{ order.restaurant.name }}</p>
                        <p class="text-xs text-gray-400">{{ order.created_at|date:"d M Y" }}</p>
                    </div>
                    <span class="text-xs font-bold text-green-600 ml-2">TZS {{ order.total_amount|floatformat:0 }}</span>
                </div>
                <div class="text-xs text-gray-500 mb-3 line-clamp-2">
                    {% for item in order.items.all|slice:":2" %}{{ item.quantity }}× {{ item.name_snapshot }}{% if not forloop.last %}, {% endif %}{% endfor %}{% if order.items.count > 2 %} +{{ order.items.count|add:"-2" }} zaidi{% endif %}
                </div>
                <form method="POST" action="{% url 'customer_app:reorder' order_id=order.id %}">
                    {% csrf_token %}
                    <button type="submit" class="w-full bg-orange-50 hover:bg-orange-100 text-orange-700 font-bold py-2 rounded-lg text-sm transition">
                        🔄 Reorder
                    </button>
                </form>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- ZONE 2B: FAVORITES -->
    {% if favorite_items %}
    <div>
        <h2 class="text-lg font-extrabold text-gray-900 mb-3">❤️ Vipendwa Vyako</h2>
        <div class="grid grid-cols-2 gap-3">
            {% for fav in favorite_items %}
            <div class="bg-white rounded-2xl shadow-sm overflow-hidden">
                <div class="h-28 bg-gray-100">
                    {% if fav.item__image %}
                    <img src="{{ fav.item__image }}" class="w-full h-full object-cover" alt="{{ fav.item__name_en }}">
                    {% else %}
                    <div class="w-full h-full flex items-center justify-center text-4xl bg-gradient-to-br from-orange-50 to-red-50">🍽️</div>
                    {% endif %}
                </div>
                <div class="p-3">
                    <p class="font-bold text-sm text-gray-900 truncate">{{ fav.item__name_en }}</p>
                    <p class="text-green-600 font-bold text-sm">TZS {{ fav.item__price|floatformat:0 }}</p>
                    <p class="text-xs text-gray-400 mt-0.5">Uliagiza mara {{ fav.count }}</p>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- ZONE 3: LOYALTY WALLET -->
    {% if loyalty %}
    <div class="bg-gradient-to-br from-purple-600 via-purple-700 to-indigo-800 rounded-3xl shadow-xl p-6 text-white relative overflow-hidden">
        <div class="absolute -top-10 -right-10 w-40 h-40 bg-white/10 rounded-full"></div>
        <div class="absolute -bottom-10 -left-10 w-32 h-32 bg-white/5 rounded-full"></div>
        <div class="relative z-10">
            <div class="flex justify-between items-start mb-4">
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
                <p class="text-xs text-yellow-200 mt-1.5 font-bold">🎉 Umefikia reward! Wasiliana na mhudumu.</p>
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

    <!-- RESTAURANTS -->
    <div id="restaurants">
        <h2 class="text-lg font-extrabold text-gray-900 mb-3">🏪 Migahawa</h2>
        <div class="space-y-2">
            {% for r in restaurants %}
            <a href="{% url 'customer_app:preorder_menu' restaurant_id=r.id %}"
               class="flex items-center gap-3 bg-white rounded-2xl shadow-sm p-3 hover:shadow-md transition">
                <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-orange-100 to-red-100 flex items-center justify-center text-2xl flex-shrink-0">🍽️</div>
                <div class="flex-1 min-w-0">
                    <p class="font-bold text-gray-900 truncate">{{ r.name }}</p>
                    <p class="text-xs text-gray-500 truncate">{{ r.region }} • {{ r.get_category_display }}</p>
                </div>
                <span class="text-orange-500 font-bold">→</span>
            </a>
            {% empty %}
            <p class="text-center text-gray-500 py-6 bg-white rounded-2xl">Hakuna migahawa kwa sasa.</p>
            {% endfor %}
        </div>
    </div>

    <!-- ZONE 4: HISTORY -->
    {% if orders %}
    <div class="bg-white rounded-3xl shadow-sm p-5">
        <h2 class="text-lg font-extrabold text-gray-900 mb-4">📋 Historia ya Oda</h2>
        <div class="space-y-3">
            {% for o in orders|slice:":6" %}
            <div class="flex justify-between items-start pb-3 border-b border-gray-100 last:border-0 last:pb-0">
                <div class="flex-1 min-w-0">
                    <p class="font-bold text-gray-900 text-sm truncate">{{ o.restaurant.name }}</p>
                    <p class="text-xs text-gray-500 font-mono">{{ o.order_number }}</p>
                    <p class="text-xs text-gray-400">{{ o.created_at|date:"d M Y, H:i" }}</p>
                </div>
                <div class="text-right ml-3">
                    <p class="font-bold text-gray-900 text-sm">TZS {{ o.total_amount|floatformat:0 }}</p>
                    <span class="inline-block text-[10px] font-bold px-2 py-0.5 rounded-full mt-1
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

    <!-- PREFERENCES -->
    <div class="bg-white rounded-3xl shadow-sm p-5">
        <div class="flex items-center justify-between mb-4">
            <h2 class="text-lg font-extrabold text-gray-900">⚙️ Mipangilio</h2>
            <a href="{% url 'customer_app:app_home' %}" class="text-xs text-orange-600 font-bold">Badilisha →</a>
        </div>
        <div class="grid grid-cols-2 gap-3 text-sm">
            <div>
                <p class="text-xs text-gray-400">Simu</p>
                <p class="font-bold text-gray-900">{{ preference.phone|default:"--" }}</p>
            </div>
            <div>
                <p class="text-xs text-gray-400">Muda wa kula</p>
                <p class="font-bold text-gray-900">{{ preference.preferred_eat_time|time:"H:i"|default:"--" }}</p>
            </div>
            <div>
                <p class="text-xs text-gray-400">Mlo</p>
                <p class="font-bold text-gray-900">{{ preference.get_preferred_meal_type_display }}</p>
            </div>
            <div>
                <p class="text-xs text-gray-400">Lugha</p>
                <p class="font-bold text-gray-900">{{ preference.get_language_display }}</p>
            </div>
        </div>
    </div>

    <p class="text-center text-xs text-gray-400 pt-2 pb-4">© 2026 MDS Restaurant Manager</p>
</main>

<!-- BOTTOM NAV -->
<nav class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 z-50 shadow-2xl">
    <div class="max-w-2xl mx-auto flex justify-around py-2">
        <a href="{% url 'customer_app:dashboard' %}" class="flex flex-col items-center gap-1 text-orange-600">
            <span class="text-xl">🏠</span>
            <span class="text-[10px] font-bold">Nyumbani</span>
        </a>
        <a href="#restaurants" class="flex flex-col items-center gap-1 text-gray-400 hover:text-orange-600 transition">
            <span class="text-xl">🏪</span>
            <span class="text-[10px] font-bold">Migahawa</span>
        </a>
        <a href="#" class="flex flex-col items-center gap-1 text-gray-400 hover:text-orange-600 transition">
            <span class="text-xl">📋</span>
            <span class="text-[10px] font-bold">Oda</span>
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
print("[OK] Dashboard template imeandikwa upya (4 zones + premium UI)")
