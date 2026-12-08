from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# 5. OWNER MATCHES (management)
# ═══════════════════════════════════════════════════════════════
Path("templates/core/match_day/owner_matches.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Mechi Zangu — {{ restaurant.name }}</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }
    .stat-card { transition: all 0.2s; }
    .stat-card:hover { transform: translateY(-2px); }
</style>
</head>
<body class="pb-8">

<header class="bg-white shadow-sm p-4 flex items-center gap-3">
    <a href="{% url 'dashboard' %}" class="text-orange-600 font-bold">←</a>
    <h1 class="font-extrabold text-gray-900">🏆 Match Day Manager</h1>
</header>

<main class="max-w-5xl mx-auto p-4 space-y-4">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl {% if m.tags == 'error' %}bg-red-50 text-red-800{% else %}bg-green-50 text-green-800{% endif %} text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    <div class="bg-white rounded-2xl shadow-sm p-6">
        <div class="flex items-center justify-between mb-4">
            <div>
                <h2 class="text-xl font-black text-gray-900">{{ restaurant.name }}</h2>
                <p class="text-sm text-gray-500">Mechi zinazoonyeshwa kwenye mgahawa wako</p>
            </div>
            <a href="/admin/core/matchevent/add/" 
               class="bg-orange-500 hover:bg-orange-600 text-white font-bold px-4 py-2 rounded-xl text-sm shadow">
                + Ongeza Mechi
            </a>
        </div>

        {% if not matches %}
        <div class="text-center py-12">
            <div class="text-6xl mb-3">⚽</div>
            <p class="font-bold text-gray-700 mb-2">Hakuna mechi bado</p>
            <p class="text-sm text-gray-500">Ongeza mechi kwa kubonyeza "+ Ongeza Mechi"</p>
        </div>
        {% else %}
        <div class="space-y-3">
            {% for match in matches %}
            <div class="bg-gray-50 rounded-xl p-4 hover:bg-gray-100 transition">
                <div class="flex items-center justify-between gap-4 flex-wrap">
                    <div class="flex-1 min-w-0">
                        <div class="flex items-center gap-2 mb-1">
                            {% if match.is_live %}
                            <span class="bg-red-500 text-white text-[10px] font-black px-2 py-0.5 rounded-full animate-pulse">LIVE</span>
                            {% elif match.is_upcoming %}
                            <span class="bg-blue-500 text-white text-[10px] font-black px-2 py-0.5 rounded-full">UPCOMING</span>
                            {% else %}
                            <span class="bg-gray-500 text-white text-[10px] font-black px-2 py-0.5 rounded-full">ENDED</span>
                            {% endif %}
                            {% if match.is_featured %}
                            <span class="bg-yellow-500 text-white text-[10px] font-black px-2 py-0.5 rounded-full">⭐ FEATURED</span>
                            {% endif %}
                        </div>
                        <p class="font-black text-gray-900">{{ match.team_home }} vs {{ match.team_away }}</p>
                        <p class="text-xs text-gray-500">{{ match.match_datetime|date:"d M Y, H:i" }} · {{ match.league }}</p>
                    </div>
                    <div class="flex gap-2">
                        <a href="{% url 'owner_reservations' match_id=match.id %}" 
                           class="bg-white border border-gray-200 hover:border-orange-500 text-gray-700 hover:text-orange-600 font-bold px-4 py-2 rounded-lg text-sm transition">
                            🪑 Reservations ({{ match.reservations.count }})
                        </a>
                        <a href="{% url 'match_detail' match_id=match.id %}" 
                           class="bg-white border border-gray-200 hover:border-blue-500 text-gray-700 hover:text-blue-600 font-bold px-4 py-2 rounded-lg text-sm transition">
                            👁️ View
                        </a>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
        {% endif %}
    </div>

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] owner_matches.html")

# ═══════════════════════════════════════════════════════════════
# 6. OWNER RESERVATIONS (manage)
# ═══════════════════════════════════════════════════════════════
Path("templates/core/match_day/owner_reservations.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Reservations — {{ match.title }}</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }</style>
</head>
<body class="pb-8">

<header class="bg-white shadow-sm p-4 flex items-center gap-3">
    <a href="{% url 'owner_matches' %}" class="text-orange-600 font-bold">←</a>
    <div>
        <h1 class="font-extrabold text-gray-900 text-sm">Reservations</h1>
        <p class="text-xs text-gray-500">{{ match.team_home }} vs {{ match.team_away }}</p>
    </div>
</header>

<main class="max-w-5xl mx-auto p-4 space-y-4">

    {% if messages %}{% for m in messages %}
    <div class="p-3 rounded-xl {% if m.tags == 'error' %}bg-red-50 text-red-800{% else %}bg-green-50 text-green-800{% endif %} text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    <!-- Stats -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3">
        <div class="bg-white rounded-xl p-3 text-center">
            <p class="text-2xl font-black text-gray-900">{{ reservations.count }}</p>
            <p class="text-xs text-gray-500">Zote</p>
        </div>
        <div class="bg-white rounded-xl p-3 text-center">
            <p class="text-2xl font-black text-yellow-600">{{ reservations|dictsort:"status"|length }}</p>
            <p class="text-xs text-gray-500">Pending</p>
        </div>
        <div class="bg-white rounded-xl p-3 text-center">
            <p class="text-2xl font-black text-green-600">
                {% for r in reservations %}{% if r.status == "CONFIRMED" %}{{ forloop.counter }}{% endif %}{% endfor %}
            </p>
            <p class="text-xs text-gray-500">Confirmed</p>
        </div>
        <div class="bg-white rounded-xl p-3 text-center">
            <p class="text-2xl font-black text-orange-600">{{ match.special_menu_items.count }}</p>
            <p class="text-xs text-gray-500">Menu Items</p>
        </div>
    </div>

    <!-- Reservations -->
    <div class="bg-white rounded-2xl shadow-sm overflow-hidden">
        <div class="p-4 border-b border-gray-100">
            <h2 class="font-black text-gray-900">🪑 Reservations</h2>
        </div>
        
        {% if not reservations %}
        <div class="text-center py-12">
            <div class="text-5xl mb-3">📭</div>
            <p class="font-bold text-gray-700">Hakuna reservations bado</p>
            <p class="text-sm text-gray-500">Wateja wataanza kuweka reservations hivi karibuni</p>
        </div>
        {% else %}
        <div class="divide-y divide-gray-100">
            {% for res in reservations %}
            <div class="p-4 hover:bg-gray-50">
                <div class="flex justify-between items-start gap-4 flex-wrap">
                    <div class="flex-1 min-w-0">
                        <div class="flex items-center gap-2 mb-1">
                            <p class="font-bold text-gray-900">{{ res.customer_name }}</p>
                            <span class="text-[10px] font-black px-2 py-0.5 rounded-full
                                {% if res.status == 'CONFIRMED' %}bg-green-100 text-green-700
                                {% elif res.status == 'PENDING' %}bg-yellow-100 text-yellow-700
                                {% elif res.status == 'CANCELLED' %}bg-red-100 text-red-700
                                {% else %}bg-gray-100 text-gray-700{% endif %}">
                                {{ res.get_status_display }}
                            </span>
                        </div>
                        <p class="text-sm text-gray-600">📱 {{ res.customer_phone }} · 👥 {{ res.party_size }} watu · 🪑 {{ res.table.label }}</p>
                        <p class="text-xs text-gray-400">📅 {{ res.reservation_date|date:"d M Y" }} · 🕐 {{ res.reservation_time|time:"H:i" }}</p>
                        {% if res.notes %}
                        <p class="text-xs text-gray-500 mt-1 italic">"{{ res.notes }}"</p>
                        {% endif %}
                    </div>
                    
                    {% if res.status == "PENDING" %}
                    <div class="flex gap-2">
                        <form method="POST" class="inline">
                            {% csrf_token %}
                            <input type="hidden" name="reservation_id" value="{{ res.id }}">
                            <input type="hidden" name="action" value="confirm">
                            <button type="submit" class="bg-green-500 hover:bg-green-600 text-white font-bold px-4 py-2 rounded-lg text-sm shadow">
                                ✓ Confirm
                            </button>
                        </form>
                        <form method="POST" class="inline" onsubmit="return confirm('Futa reservation hii?')">
                            {% csrf_token %}
                            <input type="hidden" name="reservation_id" value="{{ res.id }}">
                            <input type="hidden" name="action" value="cancel">
                            <button type="submit" class="bg-red-500 hover:bg-red-600 text-white font-bold px-4 py-2 rounded-lg text-sm shadow">
                                ✕ Cancel
                            </button>
                        </form>
                    </div>
                    {% endif %}
                </div>
            </div>
            {% endfor %}
        </div>
        {% endif %}
    </div>

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] owner_reservations.html")
