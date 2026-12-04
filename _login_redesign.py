from pathlib import Path
from datetime import datetime

p = Path("templates/core/customer/login.html")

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
<title>Ingia — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body {
        background: linear-gradient(135deg, #f97316 0%, #dc2626 100%);
        font-family: system-ui, -apple-system, sans-serif;
        min-height: 100vh;
        -webkit-tap-highlight-color: transparent;
    }
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .fade-in-up { animation: fadeInUp 0.5s ease-out; }
</style>
</head>
<body class="min-h-screen flex items-center justify-center p-4">

<!-- Decorative blobs -->
<div class="fixed top-0 right-0 w-96 h-96 bg-white rounded-full opacity-10 blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none"></div>
<div class="fixed bottom-0 left-0 w-80 h-80 bg-white rounded-full opacity-10 blur-3xl translate-y-1/2 -translate-x-1/2 pointer-events-none"></div>

<div class="max-w-md w-full relative z-10 fade-in-up">

    <!-- Brand -->
    <div class="text-center mb-6">
        <div class="inline-flex items-center gap-2 mb-3">
            <span class="text-4xl">🍽️</span>
            <span class="text-white font-black text-xl drop-shadow-lg">MDS Restaurant Manager</span>
        </div>
    </div>

    <!-- Card -->
    <div class="bg-white rounded-3xl shadow-2xl p-6 md:p-8">

        <!-- Header -->
        <div class="text-center mb-6">
            <div class="w-16 h-16 mx-auto mb-3 rounded-2xl bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white text-3xl shadow-lg">
                🔑
            </div>
            <h1 class="text-2xl font-black text-gray-900">Karibu Tena!</h1>
            <p class="text-gray-500 text-sm mt-1">Ingia kuona oda zako na points</p>
        </div>

        <!-- Messages -->
        {% if messages %}
        <div class="mb-4 space-y-2">
            {% for m in messages %}
            <div class="p-3 rounded-xl text-sm {% if m.tags == 'error' %}bg-red-50 border border-red-200 text-red-800{% else %}bg-green-50 border border-green-200 text-green-800{% endif %}">
                {{ m }}
            </div>
            {% endfor %}
        </div>
        {% endif %}

        <!-- LOGIN FORM (Juu) -->
        <form method="POST" class="space-y-4">
            {% csrf_token %}
            {% if request.GET.next %}<input type="hidden" name="next" value="{{ request.GET.next }}">{% elif request.POST.next %}<input type="hidden" name="next" value="{{ request.POST.next }}">{% endif %}

            <div>
                <label class="block text-sm font-bold text-gray-700 mb-2">Jina la kuingia / Simu</label>
                <input type="text" name="phone" required autofocus
                       placeholder="username au 0712345678"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 text-base focus:outline-none focus:border-orange-500 transition">
                <p class="text-xs text-gray-400 mt-1">Tumia username au namba ya simu uliyosajiliwa</p>
            </div>

            <div>
                <label class="block text-sm font-bold text-gray-700 mb-2">Neno la Siri</label>
                <div class="relative">
                    <input type="password" name="password" id="password" required
                           placeholder="Neno lako la siri"
                           class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 pr-12 text-base focus:outline-none focus:border-orange-500 transition">
                    <button type="button" onclick="togglePassword()" 
                            class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600">
                        <svg id="eyeIcon" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/>
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>
                        </svg>
                    </button>
                </div>
            </div>

            <button type="submit" 
                    class="w-full bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg transition">
                Ingia →
            </button>
        </form>

        <!-- Divider -->
        <div class="relative my-6">
            <div class="absolute inset-0 flex items-center">
                <div class="w-full border-t border-gray-200"></div>
            </div>
            <div class="relative flex justify-center text-xs">
                <span class="px-3 bg-white text-gray-400 font-bold uppercase tracking-wider">au</span>
            </div>
        </div>

        <!-- SIGNUP CTA (Chini) -->
        <div class="text-center">
            <p class="text-sm text-gray-600 mb-3">Hauna akaunti bado?</p>
            <a href="/app/" 
               class="block w-full bg-white border-2 border-orange-500 text-orange-600 font-extrabold py-3.5 rounded-xl hover:bg-orange-50 transition shadow-sm">
                📝 Jisajili Sasa →
            </a>
            <p class="text-xs text-gray-400 mt-3">
                Dakika 1 tu — anza kuagiza papo hapo
            </p>
        </div>

    </div>

    <!-- Footer links -->
    <div class="text-center mt-6 space-y-2">
        <p class="text-xs text-white/70">
            Ni mfanyabiashara? 
            <a href="/signup/" class="text-white font-bold underline hover:text-white/90">Chagua aina nyingine →</a>
        </p>
        <p class="text-xs text-white/50">© 2026 MDS Restaurant Manager</p>
    </div>

</div>

<script>
function togglePassword() {
    const input = document.getElementById('password');
    const icon = document.getElementById('eyeIcon');
    if (input.type === 'password') {
        input.type = 'text';
        icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21"/>';
    } else {
        input.type = 'password';
        icon.innerHTML = '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/>';
    }
}
</script>

</body>
</html>'''

p.write_text(template, encoding="utf-8")
print("[OK] customer/login.html imeandikwa (gradient + login + signup CTA)")
