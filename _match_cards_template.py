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
<script>tailwind.config = { darkMode: 'class' }</script>
<link rel="stylesheet" href="{% static 'css/match_cards.css' %}">
<style>
    body { font-family: system-ui, -apple-system, sans-serif; transition: background-color 0.3s, color 0.3s; }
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
            <a href="/app/" class="text-sm font-bold text-gray-600 dark:text-gray-300 hover:text-sky-600 dark:hover:text-sky-400 transition hidden sm:inline">Agiza</a>
            <a href="/login/" class="text-sm font-bold text-gray-600 dark:text-gray-300 hover:text-sky-600 dark:hover:text-sky-400 transition">Ingia</a>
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
        <div class="inline-flex items-center gap-2 bg-sky-50 dark:bg-sky-900/30 border border-sky-200 dark:border-sky-700 rounded-full px-4 py-2 mb-4">
            <span class="text-lg">⚽</span>
            <span class="text-xs font-black text-sky-700 dark:text-sky-300 uppercase tracking-wider">Match Day Mode</span>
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
        <div class="grid md:grid-cols-2 gap-5">
            {% for match in live %}
            <a href="{% url 'match_detail' match_id=match.id %}" class="match-card-pro match-card-live">
                <div class="match-banner">
                    {% if match.banner %}
                    <img src="{{ match.banner.url }}" class="match-banner-img" alt="">
                    {% endif %}
                    
                    <div class="match-live-badge">
                        <span class="match-live-dot"></span> LIVE
                    </div>
                    
                    <div class="match-banner-content">
                        {% if match.team_home_country %}
                        <img src="https://flagcdn.com/w160/{{ match.team_home_country|lower }}.png" 
                             alt="{{ match.team_home }}" class="match-flag-large">
                        {% endif %}
                        <span class="match-vs-badge">VS</span>
                        {% if match.team_away_country %}
                        <img src="https://flagcdn.com/w160/{{ match.team_away_country|lower }}.png" 
                             alt="{{ match.team_away }}" class="match-flag-large">
                        {% endif %}
                    </div>
                </div>
                
                <div class="match-content">
                    <div class="match-teams-row">
                        <div class="match-team">
                            {% if match.team_home_country %}
                            <img src="https://flagcdn.com/w80/{{ match.team_home_country|lower }}.png" class="match-team-flag">
                            {% endif %}
                            <p class="match-team-name">{{ match.team_home }}</p>
                        </div>
                        <span class="match-vs-text">VS</span>
                        <div class="match-team">
                            {% if match.team_away_country %}
                            <img src="https://flagcdn.com/w80/{{ match.team_away_country|lower }}.png" class="match-team-flag">
                            {% endif %}
                            <p class="match-team-name">{{ match.team_away }}</p>
                        </div>
                    </div>
                    
                    <div class="match-footer">
                        <div class="match-time">
                            <span>🕐</span> {{ match.match_datetime|time:"H:i" }}
                        </div>
                        <div class="match-restaurant">
                            {{ match.restaurant.name }} →
                        </div>
                    </div>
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
        <div class="grid md:grid-cols-2 gap-5">
            {% for match in upcoming %}
            <a href="{% url 'match_detail' match_id=match.id %}" class="match-card-pro">
                
                <!-- Banner -->
                <div class="match-banner">
                    {% if match.banner %}
                    <img src="{{ match.banner.url }}" class="match-banner-img" alt="">
                    {% endif %}
                    
                    <!-- League badge -->
                    <div class="match-league-badge">{{ match.league|default:"Match Day" }}</div>
                    
                    <!-- Date badge -->
                    <div class="match-date-badge">
                        <div class="match-date-day">{{ match.match_datetime|date:"d" }}</div>
                        <div class="match-date-month">{{ match.match_datetime|date:"M" }}</div>
                    </div>
                    
                    <!-- Flags -->
                    <div class="match-banner-content">
                        {% if match.team_home_country %}
                        <img src="https://flagcdn.com/w160/{{ match.team_home_country|lower }}.png" 
                             alt="{{ match.team_home }}" class="match-flag-large">
                        {% endif %}
                        <span class="match-vs-badge">VS</span>
                        {% if match.team_away_country %}
                        <img src="https://flagcdn.com/w160/{{ match.team_away_country|lower }}.png" 
                             alt="{{ match.team_away }}" class="match-flag-large">
                        {% endif %}
                    </div>
                </div>
                
                <!-- Content -->
                <div class="match-content">
                    <div class="match-teams-row">
                        <div class="match-team">
                            {% if match.team_home_country %}
                            <img src="https://flagcdn.com/w80/{{ match.team_home_country|lower }}.png" class="match-team-flag">
                            {% endif %}
                            <p class="match-team-name">{{ match.team_home }}</p>
                        </div>
                        <span class="match-vs-text">VS</span>
                        <div class="match-team">
                            {% if match.team_away_country %}
                            <img src="https://flagcdn.com/w80/{{ match.team_away_country|lower }}.png" class="match-team-flag">
                            {% endif %}
                            <p class="match-team-name">{{ match.team_away }}</p>
                        </div>
                    </div>
                    
                    <div class="match-footer">
                        <div class="match-time">
                            <span>🕐</span> {{ match.match_datetime|time:"H:i" }}
                        </div>
                        <div class="match-restaurant">
                            {{ match.restaurant.name }} →
                        </div>
                    </div>
                </div>
            </a>
            {% endfor %}
        </div>
        {% endif %}
    </div>

</main>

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
print("[OK] matches_list.html redesigned — premium match cards")
