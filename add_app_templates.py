from pathlib import Path

# ─── 1. onboarding.html ───
Path("templates/core/customer_app/onboarding.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Karibu — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gradient-to-br from-orange-500 to-red-600 min-h-screen p-4 flex items-center justify-center">

<div class="max-w-md w-full bg-white rounded-3xl shadow-2xl p-8">
    <div class="text-center mb-6">
        <div class="text-6xl mb-2">🍽️</div>
        <h1 class="text-3xl font-black text-gray-900">Karibu!</h1>
        <p class="text-gray-500 mt-1">Tueleze kidogo ili tukuhudumie vizuri</p>
    </div>

    {% if messages %}{% for m in messages %}
    <div class="mb-4 p-3 rounded-lg bg-red-50 text-red-700 text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    <form method="POST" action="{% url 'customer_app:save_onboarding' %}" class="space-y-4">
        {% csrf_token %}

        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Jina Lako *</label>
            <input type="text" name="full_name" required autofocus
                   placeholder="Mfano: Juma Ali"
                   class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
        </div>

        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Namba ya Simu (hiari)</label>
            <input type="tel" name="phone" placeholder="0712345678"
                   class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            <p class="text-xs text-gray-400 mt-1">Tutatumia kukutumia taarifa za oda</p>
        </div>

        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Unapendelea kula lini? *</label>
            <select name="preferred_meal_type" required
                    class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
                <option value="BREAKFAST">🌅 Asubuhi (Breakfast)</option>
                <option value="LUNCH" selected>☀️ Mchana (Lunch)</option>
                <option value="DINNER">🌙 Jioni (Dinner)</option>
            </select>
        </div>

        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Saa unayopendelea</label>
            <input type="time" name="preferred_eat_time" value="13:00"
                   class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            <p class="text-xs text-gray-400 mt-1">Tutakukumbusha kila siku kwa saa hii</p>
        </div>

        <div>
            <label class="block text-sm font-bold mb-1 text-gray-700">Lugha</label>
            <select name="language" class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
                <option value="sw" selected>Kiswahili</option>
                <option value="en">English</option>
            </select>
        </div>

        <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-4 rounded-xl shadow-lg text-lg transition">
            Anza Sasa →
        </button>

        <p class="text-xs text-gray-400 text-center mt-4">
            Huhitaji akaunti. Unaweza kuanza kuagiza papo hapo.
        </p>
    </form>
</div>
</body>
</html>''', encoding="utf-8")
print("[OK] onboarding.html")

# ─── 2. dashboard.html ───
Path("templates/core/customer_app/dashboard.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Nyumbani — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body { background: #f9fafb; }</style>
</head>
<body class="pb-20">

<!-- Header -->
<header class="bg-gradient-to-r from-orange-500 to-red-600 text-white p-6 rounded-b-3xl shadow-lg">
    <div class="max-w-2xl mx-auto">
        <p class="text-orange-100 text-sm">Karibu,</p>
        <h1 class="text-3xl font-black">{{ preference.full_name }} 👋</h1>
        {% if preference.preferred_eat_time %}
        <p class="text-orange-100 text-sm mt-2">
            🕐 Unapendelea kula saa {{ preference.preferred_eat_time|time:"H:i" }}
            ({{ preference.get_preferred_meal_type_display }})
        </p>
        {% endif %}
    </div>
</header>

<main class="max-w-2xl mx-auto px-4 mt-6 space-y-6">

    {% if messages %}{% for m in messages %}
    <div class="p-4 rounded-xl bg-green-50 text-green-800 text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    <!-- Quick Action -->
    <div class="bg-white rounded-2xl shadow-md p-6">
        <h2 class="text-xl font-extrabold mb-3 text-gray-900">🍔 Agiza Chakula</h2>
        <p class="text-gray-600 text-sm mb-4">Chagua mgahawa, ongeza vyakula, na uagize. Unaweza kuagiza hata ukiwa nyumbani!</p>
        <a href="#restaurants" class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3.5 rounded-xl text-center shadow">
            📍 Chagua Mgahawa
        </a>
    </div>

    <!-- Orders zangu -->
    {% if orders %}
    <div class="bg-white rounded-2xl shadow-md p-6">
        <h2 class="text-xl font-extrabold mb-4 text-gray-900">📋 Oda Zangu</h2>
        <div class="space-y-3">
            {% for order in orders %}
            <a href="{% url 'customer_app:order_success' order.id %}" class="block p-4 border border-gray-100 rounded-xl hover:bg-gray-50">
                <div class="flex justify-between items-start">
                    <div>
                        <p class="font-bold text-gray-900">{{ order.order_number }}</p>
                        <p class="text-xs text-gray-500">{{ order.restaurant.name }}</p>
                        {% if order.scheduled_for %}
                        <p class="text-xs text-orange-600 font-bold mt-1">📅 {{ order.scheduled_for|date:"d M Y, H:i" }}</p>
                        {% endif %}
                    </div>
                    <div class="text-right">
                        <p class="font-bold text-green-600">TZS {{ order.total_amount|floatformat:0 }}</p>
                        <p class="text-xs px-2 py-0.5 rounded-full {% if order.payment_status == 'PAID' %}bg-green-100 text-green-700{% else %}bg-orange-100 text-orange-700{% endif %}">
                            {{ order.get_payment_status_display }}
                        </p>
                    </div>
                </div>
            </a>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- Restaurants -->
    <div id="restaurants" class="bg-white rounded-2xl shadow-md p-6">
        <h2 class="text-xl font-extrabold mb-4 text-gray-900">🏪 Migahawa</h2>
        <div class="space-y-3">
            {% for r in restaurants %}
            <a href="{% url 'customer_app:preorder_menu' restaurant_id=r.id %}" 
               class="block p-4 border border-gray-100 rounded-xl hover:bg-orange-50 hover:border-orange-200 transition">
                <div class="flex items-center gap-4">
                    <div class="w-14 h-14 rounded-xl bg-orange-100 flex items-center justify-center text-2xl">
                        {% if r.logo %}🍽️{% else %}🏪{% endif %}
                    </div>
                    <div class="flex-1">
                        <p class="font-bold text-gray-900">{{ r.name }}</p>
                        <p class="text-xs text-gray-500">{{ r.region }} · {{ r.get_category_display }}</p>
                    </div>
                    <span class="text-orange-500 text-2xl">→</span>
                </div>
            </a>
            {% empty %}
            <p class="text-center text-gray-500 py-6">Hakuna migahawa kwa sasa.</p>
            {% endfor %}
        </div>
    </div>

    <!-- Preferences -->
    <div class="bg-white rounded-2xl shadow-md p-6">
        <h2 class="text-xl font-extrabold mb-3 text-gray-900">⚙️ Mipangilio</h2>
        <div class="text-sm text-gray-600 space-y-2">
            <p>📱 Simu: {{ preference.phone|default:"Haijawekwa" }}</p>
            <p>🕐 Muda: {{ preference.preferred_eat_time|time:"H:i"|default:"—" }}</p>
        </div>
        <a href="{% url 'customer_app:app_home' %}" class="inline-block mt-3 text-orange-600 font-bold text-sm hover:underline">
            Badilisha mipangilio →
        </a>
    </div>

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] dashboard.html")

# ─── 3. preorder_menu.html ───
Path("templates/core/customer_app/preorder_menu.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ restaurant.name }} — Agiza</title>
<script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 pb-20">

<header class="bg-white shadow-sm sticky top-0 z-40">
    <div class="max-w-2xl mx-auto p-4 flex justify-between items-center">
        <a href="{% url 'customer_app:dashboard' %}" class="text-orange-600 font-bold">← Nyumbani</a>
        <h1 class="font-extrabold text-gray-900">{{ restaurant.name }}</h1>
        <a href="{% url 'customer_app:preorder_cart' restaurant_id=restaurant.id %}" class="bg-orange-500 text-white px-3 py-1.5 rounded-lg text-sm font-bold">
            🛒 {{ cart|length }}
        </a>
    </div>
</header>

<main class="max-w-2xl mx-auto p-4 space-y-4">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-lg bg-green-50 text-green-800 text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    {% for cat in categories %}
    <div>
        <h2 class="text-xl font-extrabold text-gray-900 mb-3">{{ cat.name_en }}</h2>
        <div class="space-y-3">
            {% for item in cat.items.all %}
            {% if item.active and item.availability == "AVAILABLE" %}
            <div class="bg-white rounded-2xl shadow-sm overflow-hidden flex">
                <div class="w-24 h-24 bg-gray-200 flex-shrink-0">
                    {% if item.image %}
                    <img src="{{ item.image.url }}" class="w-full h-full object-cover">
                    {% else %}
                    <div class="w-full h-full flex items-center justify-center text-3xl bg-orange-50">🍽️</div>
                    {% endif %}
                </div>
                <div class="flex-1 p-3 flex flex-col">
                    <h3 class="font-bold text-gray-900">{{ item.name_en }}</h3>
                    <p class="text-xs text-gray-500 line-clamp-1">{{ item.description_en|default:"Chakula kitamu" }}</p>
                    <div class="mt-auto flex justify-between items-center">
                        <span class="font-extrabold text-green-600">TZS {{ item.price|floatformat:0 }}</span>
                        <form method="POST" action="{% url 'customer_app:preorder_add' restaurant_id=restaurant.id item_id=item.id %}">
                            {% csrf_token %}
                            <input type="hidden" name="quantity" value="1">
                            <button type="submit" class="bg-orange-500 text-white px-4 py-2 rounded-lg text-sm font-bold hover:bg-orange-600">
                                + Ongeza
                            </button>
                        </form>
                    </div>
                </div>
            </div>
            {% endif %}
            {% endfor %}
        </div>
    </div>
    {% endfor %}

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] preorder_menu.html")

# ─── 4. preorder_cart.html ───
Path("templates/core/customer_app/preorder_cart.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Cart — {{ restaurant.name }}</title>
<script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 pb-20">

<header class="bg-white shadow-sm sticky top-0 z-40">
    <div class="max-w-2xl mx-auto p-4 flex items-center gap-3">
        <a href="{% url 'customer_app:preorder_menu' restaurant_id=restaurant.id %}" class="text-orange-600 font-bold">←</a>
        <h1 class="font-extrabold text-gray-900">Cart Yako</h1>
    </div>
</header>

<main class="max-w-2xl mx-auto p-4 space-y-4">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-lg bg-red-50 text-red-800 text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    <div class="bg-white rounded-2xl shadow-md p-4">
        {% for key, item in cart.items %}
        <div class="flex justify-between py-3 border-b last:border-b-0">
            <div>
                <p class="font-bold text-gray-900">{{ item.name }}</p>
                <p class="text-sm text-gray-500">{{ item.quantity }} × TZS {{ item.unit_price }}</p>
            </div>
            <p class="font-bold text-gray-900">
                TZS {% widthratio item.unit_price 1 item.quantity %}
            </p>
        </div>
        {% empty %}
        <p class="text-center text-gray-500 py-6">Cart yako ni tupu.</p>
        {% endfor %}
    </div>

    {% if cart %}
    <div class="bg-white rounded-2xl shadow-md p-4">
        <div class="flex justify-between text-sm mb-1">
            <span class="text-gray-600">Subtotal</span>
            <span class="font-bold">TZS {{ subtotal|floatformat:0 }}</span>
        </div>
        <div class="flex justify-between text-sm mb-3">
            <span class="text-gray-600">Tax ({{ restaurant.settings.tax_pct|default:"0" }}%)</span>
            <span class="font-bold">TZS {{ tax|floatformat:0 }}</span>
        </div>
        <div class="flex justify-between text-lg border-t pt-3">
            <span class="font-extrabold">Jumla</span>
            <span class="font-extrabold text-green-600">TZS {{ total|floatformat:0 }}</span>
        </div>
    </div>

    <form method="POST" action="{% url 'customer_app:preorder_checkout' restaurant_id=restaurant.id %}" class="bg-white rounded-2xl shadow-md p-4 space-y-4">
        {% csrf_token %}

        <div>
            <label class="block text-sm font-bold mb-2 text-gray-700">Aina ya Oda</label>
            <div class="grid grid-cols-2 gap-2">
                <label class="cursor-pointer">
                    <input type="radio" name="order_type" value="TAKEAWAY" checked class="peer sr-only">
                    <div class="p-3 border-2 border-gray-200 rounded-xl text-center peer-checked:border-orange-500 peer-checked:bg-orange-50">
                        <p class="text-2xl">🥡</p>
                        <p class="text-xs font-bold">Kuchukua</p>
                    </div>
                </label>
                <label class="cursor-pointer">
                    <input type="radio" name="order_type" value="DINE_IN" class="peer sr-only">
                    <div class="p-3 border-2 border-gray-200 rounded-xl text-center peer-checked:border-orange-500 peer-checked:bg-orange-50">
                        <p class="text-2xl">🍽️</p>
                        <p class="text-xs font-bold">Kula Hapa</p>
                    </div>
                </label>
            </div>
        </div>

        <div>
            <label class="block text-sm font-bold mb-2 text-gray-700">Lini unataka?</label>
            <input type="datetime-local" name="scheduled_for" required
                   class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            <p class="text-xs text-gray-400 mt-1">Chagua tarehe na muda — unaweza kuagiza hata ukiwa nyumbani</p>
        </div>

        <div>
            <label class="block text-sm font-bold mb-2 text-gray-700">Maelezo (hiari)</label>
            <textarea name="notes" rows="2" placeholder="Mfano: Bila pilipili..."
                      class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500"></textarea>
        </div>

        <button type="submit" class="w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-4 rounded-xl shadow-lg text-lg">
            ✅ Kamilisha Oda
        </button>
    </form>
    {% endif %}

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] preorder_cart.html")

# ─── 5. order_success.html ───
Path("templates/core/customer_app/order_success.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Oda Imepokelewa</title>
<script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gradient-to-br from-green-50 to-white min-h-screen p-4 flex items-center justify-center">

<div class="max-w-md w-full bg-white rounded-3xl shadow-2xl p-8 text-center">
    <div class="w-24 h-24 mx-auto bg-green-100 rounded-full flex items-center justify-center text-6xl mb-4">
        ✅
    </div>
    <h1 class="text-2xl font-black text-gray-900 mb-2">Oda Imepokelewa!</h1>
    <p class="text-gray-600 mb-6">Asante! Oda yako imetumwa jikoni.</p>

    <div class="bg-gray-50 rounded-2xl p-4 text-left space-y-2 mb-6">
        <div class="flex justify-between">
            <span class="text-gray-500 text-sm">Namba</span>
            <span class="font-mono font-bold">{{ order.order_number }}</span>
        </div>
        <div class="flex justify-between">
            <span class="text-gray-500 text-sm">Mgahawa</span>
            <span class="font-bold">{{ order.restaurant.name }}</span>
        </div>
        {% if order.scheduled_for %}
        <div class="flex justify-between">
            <span class="text-gray-500 text-sm">Muda</span>
            <span class="font-bold text-orange-600">{{ order.scheduled_for|date:"d M, H:i" }}</span>
        </div>
        {% endif %}
        <div class="flex justify-between">
            <span class="text-gray-500 text-sm">Jumla</span>
            <span class="font-extrabold text-green-600">TZS {{ order.total_amount|floatformat:0 }}</span>
        </div>
        <div class="flex justify-between">
            <span class="text-gray-500 text-sm">Malipo</span>
            <span class="font-bold {% if order.payment_status == 'PAID' %}text-green-600{% else %}text-orange-600{% endif %}">
                {{ order.get_payment_status_display }}
            </span>
        </div>
    </div>

    <div class="space-y-2">
        <a href="{% url 'order_track' session_token=order.session.id %}" 
           class="block w-full bg-orange-500 hover:bg-orange-600 text-white font-extrabold py-3.5 rounded-xl shadow">
            👁️ Fuatilia Oda
        </a>
        <a href="{% url 'customer_app:dashboard' %}" 
           class="block w-full bg-gray-100 hover:bg-gray-200 text-gray-700 font-bold py-3 rounded-xl">
            🏠 Nyumbani
        </a>
    </div>
</div>

</body>
</html>''', encoding="utf-8")
print("[OK] order_success.html")
