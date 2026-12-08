from pathlib import Path
from datetime import datetime

p = Path("templates/core/match_day/match_detail.html")

if p.exists():
    backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[OK] Backup: {backup.name}")

template = '''{% load static %}
<!DOCTYPE html>
<html lang="sw" class="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ match.title }} — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<script>
    tailwind.config = { darkMode: 'class' }
</script>
<style>
    body { font-family: system-ui, -apple-system, sans-serif; transition: background-color 0.3s, color 0.3s; }
    .countdown-box { background: linear-gradient(135deg, #0ea5e9, #0369a1); }
    @keyframes pulse-live { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
    .live-dot { animation: pulse-live 1.5s ease-in-out infinite; }
</style>
</head>
<body class="bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 min-h-screen">

<nav class="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 sticky top-0 z-40">
    <div class="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between">
        <a href="{% url 'matches_list' %}" class="text-brand-600 dark:text-brand-400 font-bold flex items-center gap-2">
            ← Mechi
        </a>
        <div class="flex items-center gap-3">
            <span class="text-sm font-black">{{ match.restaurant.name }}</span>
            <button onclick="toggleDark()" id="darkToggle" class="bg-gray-100 dark:bg-gray-700 p-2 rounded-lg">
                <svg id="sunIcon" class="w-5 h-5 hidden" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"/>
                </svg>
                <svg id="moonIcon" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>
                </svg>
            </button>
        </div>
    </div>
</nav>

<main class="max-w-5xl mx-auto px-4 mt-6 pb-12">

    {% if messages %}{% for m in messages %}
    <div class="mb-4 p-3 rounded-xl {% if m.tags == 'error' %}bg-red-50 text-red-700 dark:bg-red-900/30 dark:text-red-300{% else %}bg-green-50 text-green-700 dark:bg-green-900/30 dark:text-green-300{% endif %} text-sm">
        {{ m }}
    </div>
    {% endfor %}{% endif %}

    <!-- HERO MATCH -->
    <div class="bg-white dark:bg-gray-800 rounded-3xl overflow-hidden mb-6 border border-gray-200 dark:border-gray-700 shadow-sm">
        
        {% if match.banner %}
        <div class="h-48 md:h-64 bg-gray-900 overflow-hidden">
            <img src="{{ match.banner.url }}" class="w-full h-full object-cover" alt="{{ match.title }}">
        </div>
        {% endif %}
        
        <div class="p-6 md:p-8">
            <!-- Badges -->
            <div class="flex items-center justify-between mb-6">
                <span class="text-xs font-black bg-brand-100 dark:bg-brand-900/40 text-brand-700 dark:text-brand-300 px-3 py-1 rounded-full">
                    {{ match.league|default:"Match Day" }}
                </span>
                <span id="statusBadge" class="text-xs font-black px-3 py-1 rounded-full
                    {% if match.is_live %}bg-red-500 text-white animate-pulse{% else %}bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300{% endif %}">
                    {% if match.is_live %}🔴 LIVE{% else %}{{ match.status_badge }}{% endif %}
                </span>
            </div>
            
            <!-- Teams with Flags -->
            <div class="grid grid-cols-3 gap-4 items-center mb-6">
                <div class="text-center">
                    {% if match.team_home_country %}
                    <img src="https://flagcdn.com/w160/{{ match.team_home_country|lower }}.png" 
                         alt="{{ match.team_home }}" class="w-24 h-16 md:w-32 md:h-20 object-cover rounded-xl shadow-lg mx-auto mb-3 border-2 border-gray-200 dark:border-gray-700">
                    {% elif match.team_home_logo %}
                    <img src="{{ match.team_home_logo.url }}" class="w-20 h-20 mx-auto object-contain mb-3" alt="">
                    {% else %}
                    <div class="w-20 h-20 mx-auto bg-gray-100 dark:bg-gray-700 rounded-full flex items-center justify-center text-3xl mb-3">🛡️</div>
                    {% endif %}
                    <p class="font-black text-base md:text-lg">{{ match.team_home }}</p>
                </div>
                <div class="text-center">
                    <p class="text-gray-400 text-sm font-black mb-1">VS</p>
                    <p class="text-2xl md:text-3xl">🆚</p>
                </div>
                <div class="text-center">
                    {% if match.team_away_country %}
                    <img src="https://flagcdn.com/w160/{{ match.team_away_country|lower }}.png" 
                         alt="{{ match.team_away }}" class="w-24 h-16 md:w-32 md:h-20 object-cover rounded-xl shadow-lg mx-auto mb-3 border-2 border-gray-200 dark:border-gray-700">
                    {% elif match.team_away_logo %}
                    <img src="{{ match.team_away_logo.url }}" class="w-20 h-20 mx-auto object-contain mb-3" alt="">
                    {% else %}
                    <div class="w-20 h-20 mx-auto bg-gray-100 dark:bg-gray-700 rounded-full flex items-center justify-center text-3xl mb-3">🛡️</div>
                    {% endif %}
                    <p class="font-black text-base md:text-lg">{{ match.team_away }}</p>
                </div>
            </div>
            
            <div class="text-center text-sm text-gray-600 dark:text-gray-400 mb-6">
                <p>📅 {{ match.match_datetime|date:"l, d F Y" }} · 🕐 {{ match.match_datetime|time:"H:i" }}</p>
            </div>

            <!-- COUNTDOWN -->
            {% if match.is_upcoming %}
            <div class="countdown-box rounded-2xl p-6 text-center mb-6 text-white">
                <p class="text-xs font-black uppercase tracking-wider mb-3 opacity-90">Mechi Inaanza Baada ya</p>
                <div id="countdown" class="grid grid-cols-4 gap-2 max-w-md mx-auto">
                    <div class="bg-white/20 backdrop-blur rounded-xl p-3">
                        <p id="cd-days" class="text-2xl md:text-3xl font-black">--</p>
                        <p class="text-xs opacity-80">Siku</p>
                    </div>
                    <div class="bg-white/20 backdrop-blur rounded-xl p-3">
                        <p id="cd-hours" class="text-2xl md:text-3xl font-black">--</p>
                        <p class="text-xs opacity-80">Masaa</p>
                    </div>
                    <div class="bg-white/20 backdrop-blur rounded-xl p-3">
                        <p id="cd-mins" class="text-2xl md:text-3xl font-black">--</p>
                        <p class="text-xs opacity-80">Dakika</p>
                    </div>
                    <div class="bg-white/20 backdrop-blur rounded-xl p-3">
                        <p id="cd-secs" class="text-2xl md:text-3xl font-black">--</p>
                        <p class="text-xs opacity-80">Sekunde</p>
                    </div>
                </div>
            </div>
            {% endif %}

            <!-- CTAs -->
            <div class="grid md:grid-cols-2 gap-3">
                <a href="{% url 'make_reservation' match_id=match.id %}" 
                   class="bg-brand-600 hover:bg-brand-700 text-white font-black py-4 px-6 rounded-xl text-center shadow-lg hover:scale-105 transition">
                    🪑 Weka Reservation
                </a>
                <a href="{% url 'customer_app:preorder_menu' restaurant_id=match.restaurant.id %}" 
                   class="bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 text-gray-900 dark:text-gray-100 font-black py-4 px-6 rounded-xl text-center transition">
                    🍽️ Agiza Chakula
                </a>
            </div>
        </div>
    </div>

    <!-- HALF-TIME PROMO -->
    {% if match.halftime_promo_title %}
    <div class="bg-amber-50 dark:bg-amber-900/20 border-2 border-amber-300 dark:border-amber-700 rounded-2xl p-5 mb-6">
        <div class="flex items-start gap-3">
            <span class="text-3xl">🎉</span>
            <div class="flex-1">
                <p class="font-black text-amber-800 dark:text-amber-300 mb-1">{{ match.halftime_promo_title }}</p>
                <p class="text-sm text-amber-700 dark:text-amber-200">{{ match.halftime_promo_message }}</p>
            </div>
        </div>
    </div>
    {% endif %}

    <!-- SPECIAL MENU -->
    {% if special_menu %}
    <div class="mb-6">
        <h2 class="text-xl font-black mb-4">🍔 Special Menu ya Mechi</h2>
        <div class="grid md:grid-cols-2 gap-4">
            {% for item in special_menu %}
            <div class="bg-white dark:bg-gray-800 rounded-2xl p-4 flex gap-4 border border-gray-200 dark:border-gray-700">
                {% if item.image %}
                <img src="{{ item.image.url }}" class="w-20 h-20 rounded-xl object-cover" alt="">
                {% else %}
                <div class="w-20 h-20 bg-gray-100 dark:bg-gray-700 rounded-xl flex items-center justify-center text-3xl">🍽️</div>
                {% endif %}
                <div class="flex-1">
                    <h3 class="font-black text-sm">{{ item.name }}</h3>
                    <p class="text-xs text-gray-500 dark:text-gray-400 line-clamp-1">{{ item.description|default:"Chakula kitamu" }}</p>
                    <div class="flex justify-between items-center mt-2">
                        <span class="font-black text-brand-600 dark:text-brand-400">TZS {{ item.price|floatformat:0 }}</span>
                        <span class="text-xs text-gray-500 dark:text-gray-400">👥 {{ item.serves }}</span>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- RESERVATIONS -->
    {% if reservations %}
    <div class="bg-white dark:bg-gray-800 rounded-2xl p-6 mb-6 border border-gray-200 dark:border-gray-700">
        <h3 class="font-black mb-3">🪑 Reservations Zilizopo</h3>
        <div class="space-y-2 text-sm">
            {% for res in reservations %}
            <div class="flex justify-between items-center p-2 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
                <span>{{ res.customer_name }} ({{ res.party_size }} watu)</span>
                <span class="text-xs font-bold {% if res.status == 'CONFIRMED' %}text-green-600 dark:text-green-400{% else %}text-amber-600 dark:text-amber-400{% endif %}">
                    {{ res.get_status_display }}
                </span>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

</main>

{% if match.is_upcoming %}
<script>
const matchTime = new Date("{{ match.match_datetime|date:'c' }}").getTime();

function updateCountdown() {
    const now = new Date().getTime();
    const diff = matchTime - now;
    
    if (diff <= 0) {
        document.getElementById("countdown").innerHTML = '<p class="col-span-4 text-white font-black text-xl">⚽ Mechi Imeanza!</p>';
        return;
    }
    
    document.getElementById("cd-days").textContent = Math.floor(diff / (1000 * 60 * 60 * 24));
    document.getElementById("cd-hours").textContent = String(Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))).padStart(2, '0');
    document.getElementById("cd-mins").textContent = String(Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))).padStart(2, '0');
    document.getElementById("cd-secs").textContent = String(Math.floor((diff % (1000 * 60)) / 1000)).padStart(2, '0');
}

updateCountdown();
setInterval(updateCountdown, 1000);
</script>
{% endif %}

<script>
function toggleDark() {
    const html = document.documentElement;
    const isDark = html.classList.contains('dark');
    if (isDark) {
        html.classList.remove('dark');
        html.classList.add('light');
        localStorage.setItem('theme', 'light');
    } else {
        html.classList.remove('light');
        html.classList.add('dark');
        localStorage.setItem('theme', 'dark');
    }
    updateIcons();
}

function updateIcons() {
    const isDark = document.documentElement.classList.contains('dark');
    document.getElementById('sunIcon').classList.toggle('hidden', !isDark);
    document.getElementById('moonIcon').classList.toggle('hidden', isDark);
}

const saved = localStorage.getItem('theme');
if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    document.documentElement.classList.remove('light');
    document.documentElement.classList.add('dark');
}
updateIcons();
</script>

</body>
</html>'''

p.write_text(template, encoding="utf-8")
print("[OK] match_detail.html redesigned (white + dark mode + flags)")
