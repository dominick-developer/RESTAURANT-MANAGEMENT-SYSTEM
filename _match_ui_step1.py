from pathlib import Path
from datetime import datetime

p = Path("templates/core/match_day/matches_list.html")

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
<meta name="theme-color" content="#ffffff">
<title>Mechi Zinazokuja — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<script>
    tailwind.config = {
        darkMode: 'class',
        theme: {
            extend: {
                colors: {
                    brand: {
                        50: '#f0f9ff',
                        100: '#e0f2fe',
                        500: '#0ea5e9',
                        600: '#0284c7',
                        700: '#0369a1',
                    }
                }
            }
        }
    }
</script>
<style>
    body { font-family: system-ui, -apple-system, sans-serif; transition: background-color 0.3s, color 0.3s; }
    .match-card { transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); }
    .match-card:hover { transform: translateY(-4px); box-shadow: 0 20px 40px -12px rgba(0,0,0,0.15); }
    .dark .match-card:hover { box-shadow: 0 20px 40px -12px rgba(0,0,0,0.5); }
    @keyframes pulse-live { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.6; transform: scale(1.2); } }
    .live-dot { animation: pulse-live 1.5s ease-in-out infinite; }
</style>
</head>
<body class="bg-gray-50 dark:bg-gray-900 text-gray-900 dark:text-gray-100 min-h-screen">

<!-- Navbar -->
<nav class="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 sticky top-0 z-40">
    <div class="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
        <a href="/welcome/" class="flex items-center gap-2">
            <span class="text-2xl">🍽️</span>
            <span class="font-black text-lg">MDS Manager</span>
        </a>
        <div class="flex items-center gap-3">
            <a href="/app/" class="text-sm font-bold text-gray-600 dark:text-gray-300 hover:text-brand-600 dark:hover:text-brand-400 transition hidden sm:inline">Agiza</a>
            <a href="/login/" class="text-sm font-bold text-gray-600 dark:text-gray-300 hover:text-brand-600 dark:hover:text-brand-400 transition">Ingia</a>
            
            <!-- Dark Mode Toggle -->
            <button onclick="toggleDark()" id="darkToggle" class="bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 p-2 rounded-lg transition" title="Badilisha mode">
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

<main class="max-w-6xl mx-auto px-4 mt-8 pb-12">

    <!-- Header -->
    <div class="text-center mb-10">
        <div class="inline-flex items-center gap-2 bg-brand-50 dark:bg-brand-900/30 border border-brand-200 dark:border-brand-700 rounded-full px-4 py-2 mb-4">
            <span class="text-lg">⚽</span>
            <span class="text-xs font-black text-brand-700 dark:text-brand-300 uppercase tracking-wider">Match Day Mode</span>
        </div>
        <h1 class="text-3xl md:text-4xl font-black mb-3">Mechi Zinazokuja 🏆</h1>
        <p class="text-gray-600 dark:text-gray-400 max-w-2xl mx-auto text-sm md:text-base">
            Tazama mechi kubwa kwenye migahawa yetu. Chagua mechi, weka reservation, na uagize finger foods kabla ya kickoff.
        </p>
    </div>

    <!-- Live Matches -->
    {% if live %}
    <div class="mb-10">
        <div class="flex items-center gap-2 mb-4">
            <span class="w-2.5 h-2.5 bg-red-500 rounded-full live-dot"></span>
            <h2 class="text-xl font-black text-red-500 uppercase tracking-wider">LIVE SASA</h2>
        </div>
        <div class="grid gap-4">
            {% for match in live %}
            <a href="{% url 'match_detail' match_id=match.id %}" 
               class="match-card bg-white dark:bg-gray-800 rounded-2xl p-6 block border-2 border-red-500/50 shadow-sm">
                <div class="flex items-center justify-between gap-4">
                    <div class="flex items-center gap-3 flex-1">
                        {% if match.team_home_country %}
                        <img src="https://flagcdn.com/w80/{{ match.team_home_country|lower }}.png" 
                             alt="{{ match.team_home }}" class="w-12 h-8 object-cover rounded shadow">
                        {% endif %}
                        <div class="flex-1 min-w-0">
                            <p class="text-xs text-red-500 font-black uppercase tracking-wider mb-1">LIVE NOW</p>
                            <p class="font-black text-lg truncate">{{ match.team_home }} vs {{ match.team_away }}</p>
                            <p class="text-xs text-gray-500 dark:text-gray-400">{{ match.restaurant.name }} · {{ match.league }}</p>
                        </div>
                        {% if match.team_away_country %}
                        <img src="https://flagcdn.com/w80/{{ match.team_away_country|lower }}.png" 
                             alt="{{ match.team_away }}" class="w-12 h-8 object-cover rounded shadow">
                        {% endif %}
                    </div>
                    <span class="text-3xl">⚽</span>
                </div>
            </a>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- Upcoming Matches -->
    <div>
        <div class="flex items-center gap-2 mb-4">
            <span class="text-xl">📅</span>
            <h2 class="text-xl font-black">Zinazokuja</h2>
        </div>

        {% if not upcoming %}
        <div class="bg-white dark:bg-gray-800 rounded-2xl p-12 text-center border border-gray-200 dark:border-gray-700">
            <div class="text-6xl mb-4">⚽</div>
            <h3 class="text-xl font-black mb-2">Hakuna mechi bado</h3>
            <p class="text-gray-600 dark:text-gray-400 text-sm">Rudi hivi karibuni — tutaongeza mechi za AFCON 2026.</p>
        </div>
        {% else %}
        <div class="grid md:grid-cols-2 gap-4">
            {% for match in upcoming %}
            <a href="{% url 'match_detail' match_id=match.id %}" 
               class="match-card bg-white dark:bg-gray-800 rounded-2xl overflow-hidden border border-gray-200 dark:border-gray-700 shadow-sm block">
                
                <!-- Banner / Flags -->
                <div class="h-32 bg-gradient-to-r from-brand-500 to-brand-700 dark:from-brand-700 dark:to-brand-900 flex items-center justify-center relative overflow-hidden">
                    {% if match.banner %}
                    <img src="{{ match.banner.url }}" class="w-full h-full object-cover" alt="{{ match.title }}">
                    {% else %}
                    <!-- Flags kwenye banner -->
                    <div class="flex items-center gap-6">
                        {% if match.team_home_country %}
                        <div class="text-center">
                            <img src="https://flagcdn.com/w160/{{ match.team_home_country|lower }}.png" 
                                 alt="{{ match.team_home }}" class="w-20 h-14 object-cover rounded-lg shadow-2xl border-2 border-white/50">
                        </div>
                        {% endif %}
                        <span class="text-white text-2xl font-black drop-shadow-lg">VS</span>
                        {% if match.team_away_country %}
                        <div class="text-center">
                            <img src="https://flagcdn.com/w160/{{ match.team_away_country|lower }}.png" 
                                 alt="{{ match.team_away }}" class="w-20 h-14 object-cover rounded-lg shadow-2xl border-2 border-white/50">
                        </div>
                        {% endif %}
                    </div>
                    {% endif %}
                </div>
                
                <div class="p-5">
                    <!-- League + Date -->
                    <div class="flex items-center justify-between mb-4">
                        <span class="text-xs font-black text-brand-600 dark:text-brand-400 uppercase tracking-wider">{{ match.league|default:"Match Day" }}</span>
                        <span class="text-xs text-gray-500 dark:text-gray-400 font-bold">{{ match.match_datetime|date:"d M Y" }}</span>
                    </div>
                    
                    <!-- Teams -->
                    <div class="flex items-center justify-between mb-4">
                        <div class="text-center flex-1">
                            {% if match.team_home_country %}
                            <img src="https://flagcdn.com/w80/{{ match.team_home_country|lower }}.png" 
                                 alt="{{ match.team_home }}" class="w-12 h-8 object-cover rounded shadow mx-auto mb-2">
                            {% elif match.team_home_logo %}
                            <img src="{{ match.team_home_logo.url }}" class="w-12 h-12 object-contain mx-auto mb-2" alt="">
                            {% else %}
                            <div class="w-12 h-12 mx-auto bg-gray-100 dark:bg-gray-700 rounded-full flex items-center justify-center mb-2 text-xl">🛡️</div>
                            {% endif %}
                            <p class="text-xs font-black truncate">{{ match.team_home }}</p>
                        </div>
                        <div class="px-3">
                            <p class="text-xs text-gray-400 font-black">VS</p>
                        </div>
                        <div class="text-center flex-1">
                            {% if match.team_away_country %}
                            <img src="https://flagcdn.com/w80/{{ match.team_away_country|lower }}.png" 
                                 alt="{{ match.team_away }}" class="w-12 h-8 object-cover rounded shadow mx-auto mb-2">
                            {% elif match.team_away_logo %}
                            <img src="{{ match.team_away_logo.url }}" class="w-12 h-12 object-contain mx-auto mb-2" alt="">
                            {% else %}
                            <div class="w-12 h-12 mx-auto bg-gray-100 dark:bg-gray-700 rounded-full flex items-center justify-center mb-2 text-xl">🛡️</div>
                            {% endif %}
                            <p class="text-xs font-black truncate">{{ match.team_away }}</p>
                        </div>
                    </div>
                    
                    <!-- Footer -->
                    <div class="flex items-center justify-between pt-3 border-t border-gray-100 dark:border-gray-700">
                        <div class="flex items-center gap-1 text-sm">
                            <span>🕐</span>
                            <span class="font-bold">{{ match.match_datetime|time:"H:i" }}</span>
                        </div>
                        <span class="text-xs font-black text-brand-600 dark:text-brand-400">{{ match.restaurant.name }} →</span>
                    </div>
                </div>
            </a>
            {% endfor %}
        </div>
        {% endif %}
    </div>

</main>

<script>
// Dark mode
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

// Load saved theme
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
print("[OK] matches_list.html redesigned (white + dark mode + flags)")
