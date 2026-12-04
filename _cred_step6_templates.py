from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# 1. RATE ORDER (Fast — under 15 secs)
# ═══════════════════════════════════════════════════════════════
Path("templates/core/credibility/rate_order.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f59e0b">
<title>Toa Maoni - MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }
    .star-btn { transition: transform 0.1s ease; cursor: pointer; }
    .star-btn:active { transform: scale(1.2); }
    .star-btn.active { filter: none; transform: scale(1.1); }
    .star-btn:not(.active) { filter: grayscale(100%) opacity(0.3); }
</style>
</head>
<body class="p-4 min-h-screen flex items-center justify-center">

<div class="max-w-md w-full bg-white rounded-3xl shadow-2xl p-6 md:p-8">

    <div class="text-center mb-6">
        <div class="text-5xl mb-2">🌟</div>
        <h1 class="text-2xl font-black text-gray-900">Toa Maoni Yako</h1>
        <p class="text-sm text-gray-500 mt-1">{{ order.restaurant.name }} · {{ order.order_number }}</p>
    </div>

    {% if messages %}{% for m in messages %}
    <div class="mb-4 p-3 rounded-xl bg-red-50 text-red-800 text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    <form method="POST" id="ratingForm" class="space-y-6">
        {% csrf_token %}

        <!-- FOOD QUALITY -->
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-2">🍽️ Ubora wa Chakula</label>
            <div class="flex justify-center gap-2" data-field="food_quality">
                {% for i in "12345" %}
                <button type="button" class="star-btn text-4xl" data-value="{{ forloop.counter }}">⭐</button>
                {% endfor %}
            </div>
            <input type="hidden" name="food_quality" id="food_quality" required>
        </div>

        <!-- CLEANLINESS -->
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-2">✨ Usafi wa Mazingira</label>
            <div class="flex justify-center gap-2" data-field="cleanliness">
                {% for i in "12345" %}
                <button type="button" class="star-btn text-4xl" data-value="{{ forloop.counter }}">⭐</button>
                {% endfor %}
            </div>
            <input type="hidden" name="cleanliness" id="cleanliness" required>
        </div>

        <!-- STAFF SERVICE -->
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-2">👨‍🍳 Huduma ya Mhudumu</label>
            <div class="flex justify-center gap-2" data-field="staff_service">
                {% for i in "12345" %}
                <button type="button" class="star-btn text-4xl" data-value="{{ forloop.counter }}">⭐</button>
                {% endfor %}
            </div>
            <input type="hidden" name="staff_service" id="staff_service" required>
        </div>

        <!-- STAFF SELECT -->
        {% if staff_list %}
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-2">👤 Nani alikuhudumia? (si lazima)</label>
            <select name="employee_id" class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-amber-500">
                <option value="">-- Chagua mhudumu --</option>
                {% for s in staff_list %}
                <option value="{{ s.id }}">{{ s.user.full_name }} ({{ s.get_role_display }})</option>
                {% endfor %}
            </select>
        </div>
        {% endif %}

        <!-- COMMENT -->
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-2">💬 Maoni ya ziada (si lazima)</label>
            <textarea name="comment" rows="2" maxlength="500" placeholder="Mfano: Chakula kilikuwa kitamu sana..."
                      class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-amber-500"></textarea>
        </div>

        <button type="submit" class="w-full bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg transition">
            Tuma Maoni ⭐
        </button>
    </form>
</div>

<script>
    document.querySelectorAll("[data-field]").forEach(group => {
        const field = group.dataset.field;
        const buttons = group.querySelectorAll(".star-btn");
        const input = document.getElementById(field);

        buttons.forEach(btn => {
            btn.addEventListener("click", () => {
                const val = parseInt(btn.dataset.value);
                input.value = val;
                buttons.forEach((b, i) => {
                    b.classList.toggle("active", i < val);
                });
            });
        });
    });
</script>
</body>
</html>''', encoding="utf-8")
print("[OK] credibility/rate_order.html")

# ═══════════════════════════════════════════════════════════════
# 2. RESTAURANT CREDIBILITY PROFILE
# ═══════════════════════════════════════════════════════════════
Path("templates/core/credibility/restaurant_profile.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#059669">
<title>{{ restaurant.name }} - Uaminifu</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }</style>
</head>
<body class="pb-8">

<header class="bg-gradient-to-br from-emerald-600 to-teal-700 text-white p-6 rounded-b-3xl shadow-xl">
    <div class="max-w-3xl mx-auto">
        <a href="{% url 'customer_app:dashboard' %}" class="text-emerald-100 text-sm">← Rudi</a>
        <h1 class="text-3xl font-black mt-2">{{ restaurant.name }}</h1>
        <p class="text-emerald-100 text-sm">{{ restaurant.region }}</p>

        {% if credibility.badges %}
        <div class="flex flex-wrap gap-2 mt-3">
            {% for badge in credibility.badges %}
            <span class="bg-yellow-400 text-yellow-900 text-xs font-black px-3 py-1 rounded-full">
                {{ badge.icon }} {{ badge.label }}
            </span>
            {% endfor %}
        </div>
        {% endif %}
    </div>
</header>

<main class="max-w-3xl mx-auto -mt-6 px-4 space-y-5 relative z-10">

    <!-- CREDIBILITY SCORE -->
    <div class="bg-white rounded-3xl shadow-lg p-6">
        <div class="flex items-center justify-between mb-4">
            <div>
                <p class="text-xs text-gray-500 uppercase font-bold">Alama ya Uaminifu</p>
                <div class="flex items-end gap-2 mt-1">
                    <span class="text-5xl font-black text-emerald-600">{{ credibility.overall_score|default:"0.0" }}</span>
                    <span class="text-gray-400 mb-2">/ 5.0</span>
                </div>
                <p class="text-sm text-gray-500 mt-1">{{ credibility.total_reviews }} reviews zilizothibitishwa</p>
            </div>
            <div class="text-6xl">🏆</div>
        </div>

        <!-- Category breakdown -->
        <div class="grid grid-cols-3 gap-2 pt-4 border-t">
            <div class="text-center">
                <p class="text-xs text-gray-500">🍽️ Chakula</p>
                <p class="text-xl font-black text-gray-900">{{ credibility.avg_food_quality|default:"0.0" }}</p>
            </div>
            <div class="text-center">
                <p class="text-xs text-gray-500">✨ Usafi</p>
                <p class="text-xl font-black text-gray-900">{{ credibility.avg_cleanliness|default:"0.0" }}</p>
            </div>
            <div class="text-center">
                <p class="text-xs text-gray-500">👨‍🍳 Huduma</p>
                <p class="text-xl font-black text-gray-900">{{ credibility.avg_staff_service|default:"0.0" }}</p>
            </div>
        </div>
    </div>

    <!-- TOP STAFF -->
    {% if top_staff %}
    <div class="bg-white rounded-3xl shadow-lg p-6">
        <h2 class="text-lg font-black text-gray-900 mb-4">🌟 Wafanyakazi Bora wa Mwezi</h2>
        <div class="space-y-2">
            {% for perf in top_staff %}
            <div class="flex items-center gap-3 p-3 bg-gradient-to-r from-amber-50 to-orange-50 rounded-xl border border-amber-200">
                <div class="w-10 h-10 bg-amber-500 text-white rounded-full flex items-center justify-center font-black">
                    {{ forloop.counter }}
                </div>
                <div class="flex-1">
                    <p class="font-bold text-gray-900">{{ perf.employee.user.full_name }}</p>
                    <p class="text-xs text-gray-500">{{ perf.employee.get_role_display }}</p>
                </div>
                <div class="text-right">
                    <p class="text-2xl font-black text-amber-600">{{ perf.avg_staff_service }}</p>
                    <p class="text-[10px] text-gray-500">{{ perf.total_ratings }} reviews</p>
                </div>
            </div>
            {% endfor %}
        </div>
        <a href="{% url 'staff_leaderboard' restaurant_id=restaurant.id %}" 
           class="block w-full mt-4 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-bold py-3 rounded-xl text-center transition">
            Ona Leaderboard Kamili →
        </a>
    </div>
    {% endif %}

    <!-- RECENT REVIEWS -->
    {% if recent_reviews %}
    <div class="bg-white rounded-3xl shadow-lg p-6">
        <h2 class="text-lg font-black text-gray-900 mb-4">💬 Maoni ya Wateja</h2>
        <div class="space-y-4">
            {% for r in recent_reviews %}
            <div class="border-b pb-4 last:border-0 last:pb-0">
                <div class="flex justify-between items-start mb-2">
                    <div>
                        <p class="text-sm font-bold text-gray-900">{{ r.customer_phone|default:"Mteja"|truncatechars:15 }}</p>
                        <p class="text-xs text-gray-400">{{ r.created_at|date:"d M Y" }}</p>
                    </div>
                    <div class="text-right">
                        <p class="text-yellow-500 text-sm">{{ r.avg_score }} ⭐</p>
                        {% if r.employee %}
                        <p class="text-[10px] text-gray-500">→ {{ r.employee.user.full_name }}</p>
                        {% endif %}
                    </div>
                </div>
                {% if r.comment %}
                <p class="text-sm text-gray-700">{{ r.comment }}</p>
                {% endif %}
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] credibility/restaurant_profile.html")

# ═══════════════════════════════════════════════════════════════
# 3. LEADERBOARD
# ═══════════════════════════════════════════════════════════════
Path("templates/core/credibility/leaderboard.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Leaderboard - {{ restaurant.name }}</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }</style>
</head>
<body class="pb-8">

<header class="bg-gradient-to-br from-amber-500 via-yellow-500 to-orange-500 text-white p-6 rounded-b-3xl shadow-xl">
    <div class="max-w-3xl mx-auto">
        <a href="{% url 'restaurant_credibility' restaurant_id=restaurant.id %}" class="text-amber-100 text-sm">← Rudi</a>
        <h1 class="text-3xl font-black mt-2">🏆 Leaderboard</h1>
        <p class="text-amber-100">{{ restaurant.name }} · {{ month_label }}</p>
    </div>
</header>

<main class="max-w-3xl mx-auto -mt-6 px-4 space-y-5 relative z-10">

    <!-- MONTHLY -->
    {% if monthly %}
    <div class="bg-white rounded-3xl shadow-lg p-6">
        <h2 class="text-lg font-black text-gray-900 mb-4">🌟 Mwezi Huu</h2>
        <div class="space-y-2">
            {% for perf in monthly %}
            <div class="flex items-center gap-3 p-3 rounded-xl 
                {% if forloop.counter == 1 %}bg-gradient-to-r from-yellow-100 to-amber-100 border-2 border-yellow-300
                {% elif forloop.counter == 2 %}bg-gray-100 border border-gray-300
                {% elif forloop.counter == 3 %}bg-orange-50 border border-orange-200
                {% else %}bg-white border border-gray-100{% endif %}">
                <div class="w-12 h-12 rounded-full flex items-center justify-center font-black text-lg
                    {% if forloop.counter == 1 %}bg-yellow-500 text-white
                    {% elif forloop.counter == 2 %}bg-gray-400 text-white
                    {% elif forloop.counter == 3 %}bg-orange-500 text-white
                    {% else %}bg-gray-200 text-gray-600{% endif %}">
                    {% if forloop.counter == 1 %}🥇
                    {% elif forloop.counter == 2 %}🥈
                    {% elif forloop.counter == 3 %}🥉
                    {% else %}{{ forloop.counter }}{% endif %}
                </div>
                <div class="flex-1">
                    <p class="font-bold text-gray-900">{{ perf.employee.user.full_name }}</p>
                    <p class="text-xs text-gray-500">{{ perf.employee.get_role_display }} · {{ perf.total_ratings }} reviews</p>
                    {% if perf.reward_issued %}
                    <p class="text-xs text-emerald-600 font-bold mt-0.5">🎁 {{ perf.reward_issued }}</p>
                    {% endif %}
                </div>
                <div class="text-right">
                    <p class="text-2xl font-black text-amber-600">{{ perf.avg_staff_service }}</p>
                    <p class="text-[10px] text-gray-500">/ 5</p>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- ALL TIME -->
    {% if all_time %}
    <div class="bg-white rounded-3xl shadow-lg p-6">
        <h2 class="text-lg font-black text-gray-900 mb-4">🏅 Wote Kwa Ujumla</h2>
        <div class="space-y-2">
            {% for s in all_time %}
            <div class="flex items-center gap-3 p-3 bg-gray-50 rounded-xl">
                <div class="w-10 h-10 rounded-full bg-emerald-100 text-emerald-700 flex items-center justify-center font-black">
                    {{ forloop.counter }}
                </div>
                <div class="flex-1">
                    <p class="font-bold text-gray-900">{{ s.employee__user__full_name }}</p>
                    <p class="text-xs text-gray-500">{{ s.total }} reviews</p>
                </div>
                <div class="text-right">
                    <p class="text-xl font-black text-emerald-600">{{ s.avg|floatformat:2 }}</p>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] credibility/leaderboard.html")

# ═══════════════════════════════════════════════════════════════
# 4. REWARD PANEL (Owner)
# ═══════════════════════════════════════════════════════════════
Path("templates/core/credibility/reward_panel.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Rewards - {{ restaurant.name }}</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }</style>
</head>
<body class="pb-8">

<header class="bg-white shadow-sm p-4 flex items-center gap-3">
    <a href="{% url 'dashboard' %}" class="text-orange-600 font-bold">←</a>
    <h1 class="font-extrabold text-gray-900">🎁 Rewards - {{ month_label }}</h1>
</header>

<main class="max-w-3xl mx-auto p-4 space-y-4">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl bg-green-50 text-green-800 text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    <div class="bg-white rounded-2xl shadow-sm p-6">
        <p class="text-sm text-gray-600 mb-4">
            Toa rewards kwa wafanyakazi waliofanya vizuri mwezi huu. Reward inaweza kuwa: pesa, vocha, au beji.
        </p>
    </div>

    {% for perf in performances %}
    <div class="bg-white rounded-2xl shadow-sm p-5">
        <div class="flex justify-between items-start mb-3">
            <div>
                <p class="font-black text-gray-900">{{ perf.employee.user.full_name }}</p>
                <p class="text-xs text-gray-500">{{ perf.employee.get_role_display }} · {{ perf.total_ratings }} reviews</p>
            </div>
            <div class="text-right">
                <p class="text-2xl font-black text-amber-600">{{ perf.avg_staff_service }}</p>
                <p class="text-[10px] text-gray-500">/ 5 ⭐</p>
            </div>
        </div>

        {% if perf.reward_issued %}
        <div class="bg-emerald-50 border border-emerald-200 rounded-xl p-3 mb-2">
            <p class="text-sm text-emerald-800">✅ Reward imetolewa: <strong>{{ perf.reward_issued }}</strong></p>
            <p class="text-xs text-emerald-600">{{ perf.reward_issued_at|date:"d M Y, H:i" }}</p>
        </div>
        {% endif %}

        <form method="POST" class="flex gap-2">
            {% csrf_token %}
            <input type="hidden" name="perf_id" value="{{ perf.id }}">
            <input type="text" name="reward" required placeholder="Mfano: TZS 50,000"
                   class="flex-1 border-2 border-gray-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-orange-500">
            <button type="submit" class="bg-orange-500 hover:bg-orange-600 text-white font-bold px-4 py-2 rounded-xl text-sm">
                Toa 🎁
            </button>
        </form>
    </div>
    {% empty %}
    <div class="bg-white rounded-2xl shadow-sm p-8 text-center">
        <p class="text-gray-500">Hakuna wafanyakazi wenye ratings mwezi huu.</p>
    </div>
    {% endfor %}

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] credibility/reward_panel.html")
