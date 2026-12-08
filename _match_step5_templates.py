from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# 1. MATCHES LIST (public)
# ═══════════════════════════════════════════════════════════════
Path("templates/core/match_day/matches_list.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#142B45">
<title>Mechi Zinazokuja — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: linear-gradient(135deg, #0f1e30 0%, #142B45 50%, #1e3a5f 100%); font-family: system-ui, -apple-system, sans-serif; min-height: 100vh; color: white; }
    @keyframes pulse-live { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.6; transform: scale(1.15); } }
    .live-dot { animation: pulse-live 1.5s ease-in-out infinite; }
    .match-card { transition: transform 0.3s ease, box-shadow 0.3s ease; }
    .match-card:hover { transform: translateY(-6px); box-shadow: 0 20px 40px -12px rgba(244,119,33,0.4); }
    .glass { background: rgba(255,255,255,0.08); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.15); }
</style>
</head>
<body class="pb-12">

<!-- Navbar -->
<nav class="glass sticky top-0 z-40">
    <div class="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
        <a href="/welcome/" class="flex items-center gap-2">
            <span class="text-2xl">🍽️</span>
            <span class="font-black">MDS Manager</span>
        </a>
        <div class="flex gap-3">
            <a href="/app/" class="text-sm font-bold hover:text-orange-400 transition">Agiza</a>
            <a href="/login/" class="text-sm font-bold text-white/80 hover:text-white transition">Ingia</a>
        </div>
    </div>
</nav>

<main class="max-w-6xl mx-auto px-4 mt-8">

    <!-- Header -->
    <div class="text-center mb-10">
        <div class="inline-flex items-center gap-2 bg-orange-500/20 border border-orange-500/40 rounded-full px-4 py-2 mb-4">
            <span class="text-2xl">⚽</span>
            <span class="text-xs font-black text-orange-300 uppercase tracking-wider">Match Day Mode</span>
        </div>
        <h1 class="text-4xl md:text-5xl font-black mb-3">
            Mechi Zinazokuja 🏆
        </h1>
        <p class="text-white/70 max-w-2xl mx-auto">
            Tazama mechi kubwa kwenye migahawa yetu. Chagua mechi, weka reservation, na uagize finger foods kabla ya kickoff.
        </p>
    </div>

    <!-- Live Matches -->
    {% if live %}
    <div class="mb-10">
        <div class="flex items-center gap-2 mb-4">
            <span class="w-3 h-3 bg-red-500 rounded-full live-dot"></span>
            <h2 class="text-2xl font-black text-red-400">🔴 LIVE SASA</h2>
        </div>
        <div class="grid gap-4">
            {% for match in live %}
            <a href="{% url 'match_detail' match_id=match.id %}" 
               class="match-card glass rounded-2xl p-6 block border-2 border-red-500/40">
                <div class="flex items-center justify-between gap-4">
                    <div class="flex-1">
                        <p class="text-xs text-red-400 font-black uppercase tracking-wider mb-2">LIVE NOW</p>
                        <div class="flex items-center gap-4">
                            <span class="text-lg font-black">{{ match.team_home }}</span>
                            <span class="text-sm text-white/60">vs</span>
                            <span class="text-lg font-black">{{ match.team_away }}</span>
                        </div>
                        <p class="text-sm text-white/60 mt-1">{{ match.restaurant.name }} · {{ match.league }}</p>
                    </div>
                    <div class="text-4xl">⚽</div>
                </div>
            </a>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- Upcoming Matches -->
    <div>
        <h2 class="text-2xl font-black mb-4">📅 Zinazokuja</h2>

        {% if not upcoming %}
        <div class="glass rounded-2xl p-12 text-center">
            <div class="text-6xl mb-4">⚽</div>
            <h3 class="text-xl font-black mb-2">Hakuna mechi bado</h3>
            <p class="text-white/60">Rudi hivi karibuni — tutaongeza mechi za AFCON 2026.</p>
        </div>
        {% else %}
        <div class="grid md:grid-cols-2 gap-4">
            {% for match in upcoming %}
            <a href="{% url 'match_detail' match_id=match.id %}" 
               class="match-card glass rounded-2xl overflow-hidden block">
                
                {% if match.banner %}
                <div class="h-40 bg-gray-900 overflow-hidden">
                    <img src="{{ match.banner.url }}" class="w-full h-full object-cover opacity-80" alt="{{ match.title }}">
                </div>
                {% else %}
                <div class="h-40 bg-gradient-to-br from-orange-500/30 to-pink-500/30 flex items-center justify-center">
                    <span class="text-7xl">⚽</span>
                </div>
                {% endif %}
                
                <div class="p-5">
                    <div class="flex items-center justify-between mb-3">
                        <span class="text-xs font-black text-orange-400 uppercase">{{ match.league|default:"Match Day" }}</span>
                        <span class="text-xs text-white/60">{{ match.match_datetime|date:"d M Y" }}</span>
                    </div>
                    
                    <div class="flex items-center justify-between mb-3">
                        <div class="text-center flex-1">
                            {% if match.team_home_logo %}
                            <img src="{{ match.team_home_logo.url }}" class="w-12 h-12 mx-auto object-contain mb-1" alt="{{ match.team_home }}">
                            {% else %}
                            <div class="w-12 h-12 mx-auto bg-white/10 rounded-full flex items-center justify-center mb-1 text-lg">🛡️</div>
                            {% endif %}
                            <p class="text-xs font-black">{{ match.team_home }}</p>
                        </div>
                        <div class="px-3">
                            <p class="text-xs text-white/50 font-black">VS</p>
                        </div>
                        <div class="text-center flex-1">
                            {% if match.team_away_logo %}
                            <img src="{{ match.team_away_logo.url }}" class="w-12 h-12 mx-auto object-contain mb-1" alt="{{ match.team_away }}">
                            {% else %}
                            <div class="w-12 h-12 mx-auto bg-white/10 rounded-full flex items-center justify-center mb-1 text-lg">🛡️</div>
                            {% endif %}
                            <p class="text-xs font-black">{{ match.team_away }}</p>
                        </div>
                    </div>
                    
                    <div class="flex items-center justify-between pt-3 border-t border-white/10">
                        <div class="flex items-center gap-1 text-sm">
                            <span>🕐</span>
                            <span class="font-bold">{{ match.match_datetime|time:"H:i" }}</span>
                        </div>
                        <span class="text-xs font-black text-orange-400">{{ match.restaurant.name }} →</span>
                    </div>
                </div>
            </a>
            {% endfor %}
        </div>
        {% endif %}
    </div>

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] matches_list.html")

# ═══════════════════════════════════════════════════════════════
# 2. MATCH DETAIL (with countdown + special menu)
# ═══════════════════════════════════════════════════════════════
Path("templates/core/match_day/match_detail.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ match.title }} — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: linear-gradient(135deg, #0f1e30 0%, #142B45 50%, #1e3a5f 100%); font-family: system-ui, -apple-system, sans-serif; min-height: 100vh; color: white; }
    .glass { background: rgba(255,255,255,0.08); backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.15); }
    .countdown-box { background: rgba(244,119,33,0.15); border: 2px solid rgba(244,119,33,0.4); }
    @keyframes pulse-live { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
    .live-dot { animation: pulse-live 1.5s ease-in-out infinite; }
</style>
</head>
<body class="pb-12">

<nav class="glass sticky top-0 z-40">
    <div class="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between">
        <a href="{% url 'matches_list' %}" class="text-orange-400 font-bold">← Mechi</a>
        <span class="text-sm font-black">{{ match.restaurant.name }}</span>
    </div>
</nav>

<main class="max-w-5xl mx-auto px-4 mt-6">

    {% if messages %}{% for m in messages %}
    <div class="mb-4 p-3 rounded-xl {% if m.tags == 'error' %}bg-red-500/20 text-red-300{% else %}bg-green-500/20 text-green-300{% endif %}">
        {{ m }}
    </div>
    {% endfor %}{% endif %}

    <!-- HERO MATCH -->
    <div class="glass rounded-3xl overflow-hidden mb-6">
        {% if match.banner %}
        <div class="h-48 md:h-64 bg-black overflow-hidden">
            <img src="{{ match.banner.url }}" class="w-full h-full object-cover" alt="{{ match.title }}">
        </div>
        {% endif %}
        
        <div class="p-6 md:p-8">
            <div class="flex items-center justify-between mb-4">
                <span class="text-xs font-black bg-orange-500 text-white px-3 py-1 rounded-full">{{ match.league|default:"Match Day" }}</span>
                <span id="statusBadge" class="text-xs font-black px-3 py-1 rounded-full
                    {% if match.is_live %}bg-red-500 animate-pulse{% else %}bg-gray-600{% endif %}">
                    {% if match.is_live %}🔴 LIVE{% else %}{{ match.status_badge }}{% endif %}
                </span>
            </div>
            
            <div class="grid grid-cols-3 gap-4 items-center mb-6">
                <div class="text-center">
                    {% if match.team_home_logo %}
                    <img src="{{ match.team_home_logo.url }}" class="w-20 h-20 mx-auto object-contain mb-2" alt="">
                    {% else %}
                    <div class="w-20 h-20 mx-auto bg-white/10 rounded-full flex items-center justify-center text-3xl mb-2">🛡️</div>
                    {% endif %}
                    <p class="font-black text-lg">{{ match.team_home }}</p>
                </div>
                <div class="text-center">
                    <p class="text-white/40 text-sm font-black mb-1">VS</p>
                    <p class="text-2xl font-black">🆚</p>
                </div>
                <div class="text-center">
                    {% if match.team_away_logo %}
                    <img src="{{ match.team_away_logo.url }}" class="w-20 h-20 mx-auto object-contain mb-2" alt="">
                    {% else %}
                    <div class="w-20 h-20 mx-auto bg-white/10 rounded-full flex items-center justify-center text-3xl mb-2">🛡️</div>
                    {% endif %}
                    <p class="font-black text-lg">{{ match.team_away }}</p>
                </div>
            </div>
            
            <div class="text-center text-sm text-white/70 mb-6">
                <p>📅 {{ match.match_datetime|date:"l, d F Y" }} · 🕐 {{ match.match_datetime|time:"H:i" }}</p>
            </div>

            <!-- COUNTDOWN -->
            {% if match.is_upcoming %}
            <div class="countdown-box rounded-2xl p-6 text-center mb-6">
                <p class="text-xs font-black text-orange-300 uppercase tracking-wider mb-2">Mechi Inaanza Baada ya</p>
                <div id="countdown" class="grid grid-cols-4 gap-2 max-w-md mx-auto">
                    <div class="bg-white/10 rounded-xl p-3">
                        <p id="cd-days" class="text-3xl font-black">--</p>
                        <p class="text-xs text-white/60">Siku</p>
                    </div>
                    <div class="bg-white/10 rounded-xl p-3">
                        <p id="cd-hours" class="text-3xl font-black">--</p>
                        <p class="text-xs text-white/60">Masaa</p>
                    </div>
                    <div class="bg-white/10 rounded-xl p-3">
                        <p id="cd-mins" class="text-3xl font-black">--</p>
                        <p class="text-xs text-white/60">Dakika</p>
                    </div>
                    <div class="bg-white/10 rounded-xl p-3">
                        <p id="cd-secs" class="text-3xl font-black">--</p>
                        <p class="text-xs text-white/60">Sekunde</p>
                    </div>
                </div>
            </div>
            {% endif %}

            <!-- CTA -->
            <div class="grid md:grid-cols-2 gap-3">
                <a href="{% url 'make_reservation' match_id=match.id %}" 
                   class="bg-gradient-to-r from-orange-500 to-red-500 text-white font-black py-4 px-6 rounded-xl text-center shadow-lg hover:scale-105 transition">
                    🪑 Weka Reservation
                </a>
                <a href="{% url 'customer_app:preorder_menu' restaurant_id=match.restaurant.id %}" 
                   class="glass text-white font-black py-4 px-6 rounded-xl text-center hover:bg-white/20 transition">
                    🍽️ Agiza Chakula
                </a>
            </div>
        </div>
    </div>

    <!-- HALF-TIME PROMO -->
    {% if match.halftime_promo_title %}
    <div class="bg-gradient-to-r from-yellow-500/20 to-orange-500/20 border-2 border-yellow-500/40 rounded-2xl p-5 mb-6">
        <div class="flex items-start gap-3">
            <span class="text-3xl">🎉</span>
            <div class="flex-1">
                <p class="font-black text-yellow-300 mb-1">{{ match.halftime_promo_title }}</p>
                <p class="text-sm text-white/80">{{ match.halftime_promo_message }}</p>
            </div>
        </div>
    </div>
    {% endif %}

    <!-- SPECIAL MENU -->
    {% if special_menu %}
    <div class="mb-6">
        <h2 class="text-2xl font-black mb-4">🍔 Special Menu ya Mechi</h2>
        <div class="grid md:grid-cols-2 gap-4">
            {% for item in special_menu %}
            <div class="glass rounded-2xl p-4 flex gap-4">
                {% if item.image %}
                <img src="{{ item.image.url }}" class="w-20 h-20 rounded-xl object-cover" alt="">
                {% else %}
                <div class="w-20 h-20 bg-white/10 rounded-xl flex items-center justify-center text-3xl">🍽️</div>
                {% endif %}
                <div class="flex-1">
                    <h3 class="font-black text-sm">{{ item.name }}</h3>
                    <p class="text-xs text-white/60 line-clamp-1">{{ item.description|default:"Chakula kitamu" }}</p>
                    <div class="flex justify-between items-center mt-2">
                        <span class="font-black text-orange-400">TZS {{ item.price|floatformat:0 }}</span>
                        <span class="text-xs text-white/50">👥 {{ item.serves }}</span>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

    <!-- RESERVATIONS ZILIZOPO -->
    {% if reservations %}
    <div class="glass rounded-2xl p-6 mb-6">
        <h3 class="font-black mb-3">🪑 Reservations Zilizopo</h3>
        <div class="space-y-2 text-sm">
            {% for res in reservations %}
            <div class="flex justify-between items-center p-2 bg-white/5 rounded-lg">
                <span>{{ res.customer_name }} ({{ res.party_size }} watu)</span>
                <span class="text-xs {% if res.status == 'CONFIRMED' %}text-green-400{% else %}text-yellow-400{% endif %}">
                    {{ res.get_status_display }}
                </span>
            </div>
            {% endfor %}
        </div>
    </div>
    {% endif %}

</main>

<!-- COUNTDOWN JS -->
{% if match.is_upcoming %}
<script>
const matchTime = new Date("{{ match.match_datetime|date:'c' }}").getTime();

function updateCountdown() {
    const now = new Date().getTime();
    const diff = matchTime - now;
    
    if (diff <= 0) {
        document.getElementById("countdown").innerHTML = '<p class="col-span-4 text-red-400 font-black text-xl">⚽ Mechi Imeanza!</p>';
        return;
    }
    
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
    const mins = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
    const secs = Math.floor((diff % (1000 * 60)) / 1000);
    
    document.getElementById("cd-days").textContent = days;
    document.getElementById("cd-hours").textContent = String(hours).padStart(2, '0');
    document.getElementById("cd-mins").textContent = String(mins).padStart(2, '0');
    document.getElementById("cd-secs").textContent = String(secs).padStart(2, '0');
}

updateCountdown();
setInterval(updateCountdown, 1000);
</script>
{% endif %}

</body>
</html>''', encoding="utf-8")
print("[OK] match_detail.html")

# ═══════════════════════════════════════════════════════════════
# 3. MAKE RESERVATION (form)
# ═══════════════════════════════════════════════════════════════
Path("templates/core/match_day/make_reservation.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Weka Reservation — {{ match.title }}</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: linear-gradient(135deg, #0f1e30 0%, #142B45 50%, #1e3a5f 100%); font-family: system-ui, -apple-system, sans-serif; min-height: 100vh; color: white; }
    .glass { background: rgba(255,255,255,0.08); backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.15); }
    input, select, textarea { background: rgba(255,255,255,0.05); color: white; }
    input::placeholder, textarea::placeholder { color: rgba(255,255,255,0.4); }
    select option { background: #142B45; color: white; }
</style>
</head>
<body class="pb-12">

<nav class="glass sticky top-0 z-40">
    <div class="max-w-3xl mx-auto px-4 py-4 flex items-center justify-between">
        <a href="{% url 'match_detail' match_id=match.id %}" class="text-orange-400 font-bold">← Rudi</a>
        <span class="text-sm font-black">Reservation</span>
    </div>
</nav>

<main class="max-w-3xl mx-auto px-4 mt-6">

    <div class="text-center mb-6">
        <h1 class="text-3xl font-black mb-2">🪑 Weka Reservation</h1>
        <p class="text-white/60 text-sm">
            {{ match.team_home }} vs {{ match.team_away }} · {{ match.match_datetime|date:"d M Y, H:i" }}
        </p>
    </div>

    {% if messages %}{% for m in messages %}
    <div class="mb-3 p-3 rounded-xl bg-red-500/20 text-red-300 text-sm">{{ m }}</div>
    {% endfor %}{% endif %}

    <form method="POST" class="glass rounded-2xl p-6 space-y-4">
        {% csrf_token %}

        <div class="grid md:grid-cols-2 gap-4">
            <div>
                <label class="block text-sm font-bold mb-2">Jina Lako *</label>
                <input type="text" name="customer_name" required
                       value="{{ form_data.customer_name|default:'' }}"
                       placeholder="Juma Ali"
                       class="w-full border-2 border-white/20 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            </div>
            <div>
                <label class="block text-sm font-bold mb-2">Namba ya Simu *</label>
                <input type="tel" name="customer_phone" required
                       value="{{ form_data.customer_phone|default:'' }}"
                       placeholder="0712345678"
                       class="w-full border-2 border-white/20 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            </div>
        </div>

        <div class="grid md:grid-cols-2 gap-4">
            <div>
                <label class="block text-sm font-bold mb-2">Email (si lazima)</label>
                <input type="email" name="customer_email"
                       value="{{ form_data.customer_email|default:'' }}"
                       placeholder="juma@email.com"
                       class="w-full border-2 border-white/20 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            </div>
            <div>
                <label class="block text-sm font-bold mb-2">Idadi ya Watu *</label>
                <input type="number" name="party_size" min="1" max="20" required
                       value="{{ form_data.party_size|default:'2' }}"
                       class="w-full border-2 border-white/20 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            </div>
        </div>

        <div>
            <label class="block text-sm font-bold mb-2">Chagua Meza *</label>
            <select name="table_id" required
                    class="w-full border-2 border-white/20 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
                <option value="">-- Chagua meza --</option>
                {% for table in tables %}
                <option value="{{ table.id }}"
                        {% if form_data.table_id == table.id|stringformat:"s" %}selected{% endif %}>
                    Meza {{ table.label }} ({{ table.capacity }} watu) — {{ table.area.name|default:"Main" }}
                </option>
                {% endfor %}
            </select>
        </div>

        <div class="grid md:grid-cols-2 gap-4">
            <div>
                <label class="block text-sm font-bold mb-2">Tarehe *</label>
                <input type="date" name="reservation_date" required
                       value="{{ form_data.reservation_date|default:match.match_datetime|date:'Y-m-d' }}"
                       class="w-full border-2 border-white/20 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            </div>
            <div>
                <label class="block text-sm font-bold mb-2">Muda *</label>
                <input type="time" name="reservation_time" required
                       value="{{ form_data.reservation_time|default:match.match_datetime|date:'H:i' }}"
                       class="w-full border-2 border-white/20 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">
            </div>
        </div>

        <div>
            <label class="block text-sm font-bold mb-2">Maelezo (si lazima)</label>
            <textarea name="notes" rows="3"
                      placeholder="Mfano: Tunahitaji meza karibu na TV"
                      class="w-full border-2 border-white/20 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500">{{ form_data.notes|default:'' }}</textarea>
        </div>

        <button type="submit" 
                class="w-full bg-gradient-to-r from-orange-500 to-red-500 text-white font-black py-4 rounded-xl shadow-lg hover:scale-105 transition">
            Tuma Reservation →
        </button>
    </form>

</main>

</body>
</html>''', encoding="utf-8")
print("[OK] make_reservation.html")

# ═══════════════════════════════════════════════════════════════
# 4. RESERVATION SUCCESS
# ═══════════════════════════════════════════════════════════════
Path("templates/core/match_day/reservation_success.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Reservation Imepokelewa — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: linear-gradient(135deg, #0f1e30 0%, #142B45 50%, #1e3a5f 100%); font-family: system-ui, -apple-system, sans-serif; min-height: 100vh; color: white; }
    .glass { background: rgba(255,255,255,0.08); backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.15); }
    @keyframes bounceIn { 0% { transform: scale(0); } 50% { transform: scale(1.15); } 100% { transform: scale(1); } }
    .bounce-in { animation: bounceIn 0.6s ease-out; }
</style>
</head>
<body class="p-4 flex items-center justify-center min-h-screen">

<div class="max-w-md w-full">

    <div class="glass rounded-3xl p-8 text-center">
        
        <div class="w-24 h-24 mx-auto bg-green-500/20 border-4 border-green-500 rounded-full flex items-center justify-center text-5xl mb-6 bounce-in">
            ✅
        </div>
        
        <h1 class="text-3xl font-black mb-3">Reservation Imepokelewa!</h1>
        <p class="text-white/70 mb-6">
            Asante {{ reservation.customer_name }}! Tutakupigia simu <strong>{{ reservation.customer_phone }}</strong> kuthibitisha reservation yako.
        </p>

        <div class="bg-white/5 rounded-xl p-4 text-left space-y-2 mb-6">
            <div class="flex justify-between text-sm">
                <span class="text-white/60">Mechi:</span>
                <span class="font-bold">{{ match.team_home }} vs {{ match.team_away }}</span>
            </div>
            <div class="flex justify-between text-sm">
                <span class="text-white/60">Meza:</span>
                <span class="font-bold">{{ reservation.table.label }}</span>
            </div>
            <div class="flex justify-between text-sm">
                <span class="text-white/60">Watu:</span>
                <span class="font-bold">{{ reservation.party_size }}</span>
            </div>
            <div class="flex justify-between text-sm">
                <span class="text-white/60">Muda:</span>
                <span class="font-bold">{{ reservation.reservation_date|date:"d M Y" }} · {{ reservation.reservation_time|time:"H:i" }}</span>
            </div>
            <div class="flex justify-between text-sm">
                <span class="text-white/60">Status:</span>
                <span class="font-bold text-yellow-400">{{ reservation.get_status_display }}</span>
            </div>
        </div>

        <div class="space-y-2">
            <a href="{% url 'match_detail' match_id=match.id %}" 
               class="block w-full bg-gradient-to-r from-orange-500 to-red-500 text-white font-black py-3 rounded-xl">
                ← Rudi kwenye Mechi
            </a>
            <a href="{% url 'matches_list' %}" 
               class="block w-full bg-white/10 text-white font-bold py-3 rounded-xl hover:bg-white/20 transition">
                Mechi Zote
            </a>
        </div>
    </div>
</div>

</body>
</html>''', encoding="utf-8")
print("[OK] reservation_success.html")
