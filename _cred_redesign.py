from pathlib import Path
from datetime import datetime

p = Path("templates/core/credibility/restaurant_profile.html")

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
<meta name="theme-color" content="#047857">
<title>{{ restaurant.name }} — Uaminifu</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: #f8fafc; font-family: system-ui, -apple-system, sans-serif; -webkit-tap-highlight-color: transparent; }
    @keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }
    @keyframes shimmer { 0% { background-position: -1000px 0; } 100% { background-position: 1000px 0; } }
    @keyframes scaleIn { from { transform: scale(0.9); opacity: 0; } to { transform: scale(1); opacity: 1; } }
    .animate-float { animation: float 4s ease-in-out infinite; }
    .animate-scale-in { animation: scaleIn 0.4s ease-out; }
    .glass { background: rgba(255,255,255,0.15); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.2); }
    .gold-glow { box-shadow: 0 0 30px rgba(251, 191, 36, 0.3); }
    .card-hover { transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); }
    .card-hover:hover { transform: translateY(-4px); box-shadow: 0 20px 40px -12px rgba(0,0,0,0.15); }
    .score-ring { transform: rotate(-90deg); }
    .score-ring circle { transition: stroke-dashoffset 1.5s ease-out; }
</style>
</head>
<body class="pb-12">

<!-- ═══ HERO SECTION ═══ -->
<section class="relative overflow-hidden">
    <!-- Background gradient -->
    <div class="absolute inset-0 bg-gradient-to-br from-emerald-700 via-emerald-600 to-teal-700"></div>
    
    <!-- Decorative blobs -->
    <div class="absolute top-0 right-0 w-96 h-96 bg-amber-400 rounded-full opacity-10 blur-3xl -translate-y-1/2 translate-x-1/2"></div>
    <div class="absolute bottom-0 left-0 w-80 h-80 bg-teal-400 rounded-full opacity-10 blur-3xl translate-y-1/2 -translate-x-1/2"></div>
    
    <!-- Decorative dots pattern -->
    <div class="absolute inset-0 opacity-5" style="background-image: radial-gradient(circle, white 1px, transparent 1px); background-size: 24px 24px;"></div>

    <div class="relative max-w-5xl mx-auto px-4 pt-8 pb-20">
        <!-- Back button -->
        <a href="{% url 'customer_app:dashboard' %}" class="inline-flex items-center gap-2 text-white/80 hover:text-white text-sm font-bold mb-6 group">
            <svg class="w-5 h-5 group-hover:-translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
            </svg>
            Rudi
        </a>

        <div class="grid md:grid-cols-5 gap-8 items-center">
            <!-- Left: Restaurant info + badges -->
            <div class="md:col-span-3 text-white">
                <div class="flex items-center gap-3 mb-3">
                    <div class="w-16 h-16 rounded-2xl bg-white/20 backdrop-blur-sm flex items-center justify-center text-3xl border border-white/30 animate-float">
                        🍽️
                    </div>
                    <div>
                        <p class="text-emerald-100 text-xs font-bold uppercase tracking-wider">Verified Restaurant</p>
                        <h1 class="text-3xl md:text-4xl font-black leading-tight">{{ restaurant.name }}</h1>
                    </div>
                </div>
                <p class="text-emerald-100 text-sm mb-4 flex items-center gap-1">
                    <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"/></svg>
                    {{ restaurant.region }}
                </p>

                {% if credibility.badges %}
                <div class="flex flex-wrap gap-2">
                    {% for badge in credibility.badges %}
                    <span class="inline-flex items-center gap-1.5 bg-gradient-to-r from-amber-400 to-yellow-500 text-amber-900 text-xs font-black px-3 py-1.5 rounded-full shadow-lg">
                        <span>{{ badge.icon }}</span>
                        <span>{{ badge.label }}</span>
                    </span>
                    {% endfor %}
                </div>
                {% endif %}
            </div>

            <!-- Right: Score circle -->
            <div class="md:col-span-2 flex justify-center md:justify-end">
                <div class="relative animate-scale-in">
                    <div class="absolute inset-0 bg-gradient-to-br from-amber-300 to-yellow-500 rounded-full blur-2xl opacity-30 animate-float"></div>
                    
                    <div class="relative w-48 h-48">
                        <!-- SVG Progress Ring -->
                        <svg class="score-ring w-full h-full" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="42" stroke="rgba(255,255,255,0.15)" stroke-width="8" fill="none"/>
                            <circle cx="50" cy="50" r="42" stroke="url(#scoreGradient)" stroke-width="8" fill="none"
                                    stroke-linecap="round"
                                    stroke-dasharray="263.89"
                                    stroke-dashoffset="{% widthratio credibility.overall_score|default:0 5 263 %}"
                                    style="stroke-dashoffset: 263.89px; animation: drawRing 1.5s ease-out forwards;"/>
                            <defs>
                                <linearGradient id="scoreGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                                    <stop offset="0%" stop-color="#fbbf24"/>
                                    <stop offset="100%" stop-color="#f59e0b"/>
                                </linearGradient>
                            </defs>
                        </svg>
                        
                        <!-- Score text -->
                        <div class="absolute inset-0 flex flex-col items-center justify-center">
                            <span class="text-5xl font-black text-white leading-none">{{ credibility.overall_score|default:"0.0" }}</span>
                            <span class="text-white/70 text-xs font-bold mt-1">/ 5.0</span>
                            <div class="flex items-center gap-0.5 mt-1">
                                {% for i in "12345" %}
                                <span class="text-amber-300 text-sm">★</span>
                                {% endfor %}
                            </div>
                        </div>
                    </div>
                    
                    <p class="text-center text-white/80 text-xs font-bold mt-3">{{ credibility.total_reviews|default:0 }} reviews zilizothibitishwa</p>
                </div>
            </div>
        </div>
    </div>

    <!-- Wave bottom -->
    <svg class="absolute bottom-0 left-0 right-0 w-full h-16" viewBox="0 0 1440 64" preserveAspectRatio="none">
        <path fill="#f8fafc" d="M0,32 C240,64 480,0 720,32 C960,64 1200,0 1440,32 L1440,64 L0,64 Z"/>
    </svg>
</section>

<style>
@keyframes drawRing {
    from { stroke-dashoffset: 263.89; }
    to { stroke-dashoffset: calc(263.89 - (263.89 * {{ credibility.overall_score|default:0 }} / 5)); }
}
</style>

<!-- ═══ MAIN CONTENT ═══ -->
<main class="max-w-5xl mx-auto px-4 -mt-8 space-y-6 relative z-10">

    <!-- ═══ CATEGORY BREAKDOWN ═══ -->
    <div class="bg-white rounded-3xl shadow-xl p-6 md:p-8 card-hover">
        <div class="flex items-center gap-2 mb-6">
            <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center text-white text-lg">
                📊
            </div>
            <div>
                <h2 class="text-xl font-black text-gray-900">Alama kwa Kila Kipengele</h2>
                <p class="text-xs text-gray-500">Wastani kutoka reviews zilizothibitishwa</p>
            </div>
        </div>

        <div class="grid md:grid-cols-3 gap-4">
            <!-- Food Quality -->
            <div class="bg-gradient-to-br from-orange-50 to-amber-50 rounded-2xl p-5 border border-orange-100 relative overflow-hidden">
                <div class="absolute top-0 right-0 w-20 h-20 bg-orange-200 rounded-full opacity-20 blur-xl"></div>
                <div class="relative">
                    <div class="flex items-center justify-between mb-3">
                        <span class="text-3xl">🍽️</span>
                        <span class="text-2xl font-black text-orange-600">{{ credibility.avg_food_quality|default:"0.0" }}</span>
                    </div>
                    <p class="text-xs font-bold text-orange-900 uppercase tracking-wider mb-2">Ubora wa Chakula</p>
                    <div class="h-2 bg-orange-100 rounded-full overflow-hidden">
                        <div class="h-full bg-gradient-to-r from-orange-400 to-amber-500 rounded-full transition-all duration-1000" 
                             style="width: {% widthratio credibility.avg_food_quality|default:0 5 100 %}%"></div>
                    </div>
                    <p class="text-[10px] text-orange-600 mt-1.5 font-medium">kati ya 5.0</p>
                </div>
            </div>

            <!-- Cleanliness -->
            <div class="bg-gradient-to-br from-emerald-50 to-teal-50 rounded-2xl p-5 border border-emerald-100 relative overflow-hidden">
                <div class="absolute top-0 right-0 w-20 h-20 bg-emerald-200 rounded-full opacity-20 blur-xl"></div>
                <div class="relative">
                    <div class="flex items-center justify-between mb-3">
                        <span class="text-3xl">✨</span>
                        <span class="text-2xl font-black text-emerald-600">{{ credibility.avg_cleanliness|default:"0.0" }}</span>
                    </div>
                    <p class="text-xs font-bold text-emerald-900 uppercase tracking-wider mb-2">Usafi wa Mazingira</p>
                    <div class="h-2 bg-emerald-100 rounded-full overflow-hidden">
                        <div class="h-full bg-gradient-to-r from-emerald-400 to-teal-500 rounded-full transition-all duration-1000" 
                             style="width: {% widthratio credibility.avg_cleanliness|default:0 5 100 %}%"></div>
                    </div>
                    <p class="text-[10px] text-emerald-600 mt-1.5 font-medium">kati ya 5.0</p>
                </div>
            </div>

            <!-- Staff Service -->
            <div class="bg-gradient-to-br from-purple-50 to-indigo-50 rounded-2xl p-5 border border-purple-100 relative overflow-hidden">
                <div class="absolute top-0 right-0 w-20 h-20 bg-purple-200 rounded-full opacity-20 blur-xl"></div>
                <div class="relative">
                    <div class="flex items-center justify-between mb-3">
                        <span class="text-3xl">👨‍🍳</span>
                        <span class="text-2xl font-black text-purple-600">{{ credibility.avg_staff_service|default:"0.0" }}</span>
                    </div>
                    <p class="text-xs font-bold text-purple-900 uppercase tracking-wider mb-2">Huduma ya Mhudumu</p>
                    <div class="h-2 bg-purple-100 rounded-full overflow-hidden">
                        <div class="h-full bg-gradient-to-r from-purple-400 to-indigo-500 rounded-full transition-all duration-1000" 
                             style="width: {% widthratio credibility.avg_staff_service|default:0 5 100 %}%"></div>
                    </div>
                    <p class="text-[10px] text-purple-600 mt-1.5 font-medium">kati ya 5.0</p>
                </div>
            </div>
        </div>
    </div>

    <!-- ═══ TOP STAFF PODIUM ═══ -->
    {% if top_staff %}
    <div class="bg-white rounded-3xl shadow-xl p-6 md:p-8 card-hover">
        <div class="flex items-center justify-between mb-6">
            <div class="flex items-center gap-2">
                <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-400 to-yellow-500 flex items-center justify-center text-white text-lg">
                    🏆
                </div>
                <div>
                    <h2 class="text-xl font-black text-gray-900">Wafanyakazi Bora</h2>
                    <p class="text-xs text-gray-500">Mwezi huu</p>
                </div>
            </div>
            <a href="{% url 'staff_leaderboard' restaurant_id=restaurant.id %}" 
               class="text-xs font-bold text-emerald-600 hover:text-emerald-700 flex items-center gap-1">
                Zote
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/>
                </svg>
            </a>
        </div>

        <!-- Podium for top 3, list for rest -->
        <div class="space-y-3">
            {% for perf in top_staff|slice:":5" %}
            <div class="relative flex items-center gap-4 p-4 rounded-2xl transition-all
                {% if forloop.counter == 1 %}bg-gradient-to-r from-yellow-50 via-amber-50 to-yellow-50 border-2 border-amber-300 shadow-lg gold-glow
                {% elif forloop.counter == 2 %}bg-gradient-to-r from-gray-50 to-slate-50 border-2 border-gray-300
                {% elif forloop.counter == 3 %}bg-gradient-to-r from-orange-50 to-amber-50 border-2 border-orange-300
                {% else %}bg-gray-50 border border-gray-100{% endif %}">
                
                <!-- Rank medal -->
                <div class="relative flex-shrink-0">
                    {% if forloop.counter == 1 %}
                    <div class="w-14 h-14 rounded-full bg-gradient-to-br from-yellow-400 to-amber-500 flex items-center justify-center text-2xl font-black text-white shadow-lg ring-4 ring-amber-200">
                        🥇
                    </div>
                    {% elif forloop.counter == 2 %}
                    <div class="w-14 h-14 rounded-full bg-gradient-to-br from-gray-300 to-slate-400 flex items-center justify-center text-2xl font-black text-white shadow-lg ring-4 ring-gray-200">
                        🥈
                    </div>
                    {% elif forloop.counter == 3 %}
                    <div class="w-14 h-14 rounded-full bg-gradient-to-br from-orange-400 to-amber-600 flex items-center justify-center text-2xl font-black text-white shadow-lg ring-4 ring-orange-200">
                        🥉
                    </div>
                    {% else %}
                    <div class="w-14 h-14 rounded-full bg-white border-2 border-gray-200 flex items-center justify-center text-lg font-black text-gray-500">
                        {{ forloop.counter }}
                    </div>
                    {% endif %}
                </div>

                <!-- Name & role -->
                <div class="flex-1 min-w-0">
                    <p class="font-black text-gray-900 truncate">{{ perf.employee.user.full_name }}</p>
                    <p class="text-xs text-gray-500">{{ perf.employee.get_role_display }} · {{ perf.total_ratings }} reviews</p>
                    {% if perf.reward_issued %}
                    <p class="text-xs font-bold text-emerald-600 mt-0.5">🎁 {{ perf.reward_issued }}</p>
                    {% endif %}
                </div>

                <!-- Score -->
                <div class="text-right flex-shrink-0">
                    <div class="flex items-baseline gap-1">
                        <span class="text-3xl font-black
                            {% if forloop.counter == 1 %}text-amber-600
                            {% elif forloop.counter == 2 %}text-gray-600
                            {% elif forloop.counter == 3 %}text-orange-600
                            {% else %}text-emerald-600{% endif %}">
                            {{ perf.avg_staff_service }}
                        </span>
                        <span class="text-xs text-gray-400">/5</span>
                    </div>
                    <div class="flex justify-end gap-0.5 mt-1">
                        {% for i in "12345" %}
                        <span class="text-xs text-amber-400">★</span>
                        {% endfor %}
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- ═══ RECENT REVIEWS ═══ -->
    {% if recent_reviews %}
    <div class="bg-white rounded-3xl shadow-xl p-6 md:p-8 card-hover">
        <div class="flex items-center justify-between mb-6">
            <div class="flex items-center gap-2">
                <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white text-lg">
                    💬
                </div>
                <div>
                    <h2 class="text-xl font-black text-gray-900">Maoni ya Wateja</h2>
                    <p class="text-xs text-gray-500">Reviews za hivi karibuni</p>
                </div>
            </div>
        </div>

        <div class="space-y-4">
            {% for r in recent_reviews %}
            <div class="relative bg-gradient-to-br from-gray-50 to-white rounded-2xl p-5 border border-gray-100 card-hover">
                <!-- Quote mark -->
                <div class="absolute top-3 right-4 text-6xl text-gray-200 font-serif leading-none">"</div>

                <div class="flex items-start gap-3 mb-3 relative">
                    <!-- Avatar -->
                    <div class="w-11 h-11 rounded-full bg-gradient-to-br from-emerald-400 to-teal-500 flex items-center justify-center text-white font-black flex-shrink-0">
                        {{ r.customer_phone|default:"M"|first|upper }}
                    </div>
                    <div class="flex-1 min-w-0">
                        <div class="flex items-center justify-between gap-2">
                            <p class="font-bold text-gray-900 text-sm truncate">
                                {{ r.customer_phone|default:"Mteja"|truncatechars:15 }}
                            </p>
                            <span class="inline-flex items-center gap-1 bg-amber-100 text-amber-800 text-xs font-black px-2 py-0.5 rounded-full flex-shrink-0">
                                {{ r.avg_score }} ⭐
                            </span>
                        </div>
                        <p class="text-[11px] text-gray-400">{{ r.created_at|date:"d M Y" }}</p>
                    </div>
                </div>

                {% if r.comment %}
                <p class="text-sm text-gray-700 leading-relaxed mb-3 relative">{{ r.comment }}</p>
                {% endif %}

                <!-- Category mini-scores -->
                <div class="flex flex-wrap items-center gap-2 pt-3 border-t border-gray-100">
                    <span class="inline-flex items-center gap-1 text-[10px] font-bold text-orange-600 bg-orange-50 px-2 py-1 rounded-full">
                        🍽️ {{ r.food_quality }}/5
                    </span>
                    <span class="inline-flex items-center gap-1 text-[10px] font-bold text-emerald-600 bg-emerald-50 px-2 py-1 rounded-full">
                        ✨ {{ r.cleanliness }}/5
                    </span>
                    <span class="inline-flex items-center gap-1 text-[10px] font-bold text-purple-600 bg-purple-50 px-2 py-1 rounded-full">
                        👨‍🍳 {{ r.staff_service }}/5
                    </span>
                    {% if r.employee %}
                    <span class="ml-auto inline-flex items-center gap-1 text-[10px] font-bold text-gray-600 bg-gray-100 px-2 py-1 rounded-full">
                        <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clip-rule="evenodd"/></svg>
                        {{ r.employee.user.full_name|truncatechars:12 }}
                    </span>
                    {% endif %}
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    {% else %}
    <!-- Empty state -->
    <div class="bg-white rounded-3xl shadow-xl p-12 text-center card-hover">
        <div class="text-7xl mb-4">💬</div>
        <h3 class="text-xl font-black text-gray-900 mb-2">Hakuna maoni bado</h3>
        <p class="text-sm text-gray-500">Kuwa mteja wa kwanza kutoa maoni yako!</p>
    </div>
    {% endif %}

    <!-- ═══ CTA: ORDER NOW ═══ -->
    <div class="bg-gradient-to-br from-orange-500 via-orange-600 to-red-600 rounded-3xl shadow-xl p-8 text-center relative overflow-hidden">
        <div class="absolute top-0 right-0 w-40 h-40 bg-white/10 rounded-full blur-2xl"></div>
        <div class="relative">
            <p class="text-white/80 text-sm font-bold mb-2">Tayari kuonja?</p>
            <h3 class="text-2xl md:text-3xl font-black text-white mb-4">Agiza kutoka {{ restaurant.name }}</h3>
            <a href="{% url 'customer_app:preorder_menu' restaurant_id=restaurant.id %}"
               class="inline-flex items-center gap-2 bg-white text-orange-600 font-black py-3.5 px-8 rounded-xl shadow-lg hover:bg-orange-50 transition">
                🍽️ Angalia Menu
            </a>
        </div>
    </div>

</main>

</body>
</html>'''

p.write_text(template, encoding="utf-8")
print("[OK] Premium credibility page imeandikwa")
