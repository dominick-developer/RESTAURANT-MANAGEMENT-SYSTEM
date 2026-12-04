from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# 1. CHOICE PAGE
# ═══════════════════════════════════════════════════════════════
Path("templates/core/signup/choice.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316">
<title>Jisajili — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>
    body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }
    .option-card { transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease; }
    .option-card:hover { transform: translateY(-4px); box-shadow: 0 20px 40px -12px rgba(0,0,0,0.15); border-color: #f97316; }
</style>
</head>
<body class="min-h-screen flex items-center justify-center p-4">

<div class="max-w-5xl w-full">

    <div class="text-center mb-10">
        <div class="inline-flex items-center gap-2 mb-4">
            <span class="text-4xl">🍽️</span>
            <span class="font-black text-2xl text-gray-900">MDS Restaurant Manager</span>
        </div>
        <h1 class="text-3xl md:text-4xl font-black text-gray-900 mb-3">Karibu! Wewe ni nani?</h1>
        <p class="text-gray-500 max-w-md mx-auto">Chagua aina ya akaunti unayotaka kuunda ili tukuunganishe na huduma sahihi.</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-5">

        <!-- Mteja -->
        <a href="{% url 'signup_customer' %}" class="option-card block bg-white rounded-3xl shadow-md p-8 border-2 border-gray-100 text-center">
            <div class="w-20 h-20 mx-auto mb-5 rounded-2xl bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white text-4xl shadow-lg">
                🛒
            </div>
            <h2 class="text-xl font-black text-gray-900 mb-2">Mteja</h2>
            <p class="text-sm text-gray-500 mb-6 leading-relaxed">Agiza chakula, fuatilia oda zako, na upate rewards kila unapokula.</p>
            <span class="inline-block bg-orange-500 text-white font-bold py-2.5 px-6 rounded-xl text-sm shadow">
                Anza Kujisajili →
            </span>
        </a>

        <!-- Mwanzilishi -->
        <a href="{% url 'signup_owner' %}" class="option-card block bg-white rounded-3xl shadow-md p-8 border-2 border-gray-100 text-center">
            <div class="w-20 h-20 mx-auto mb-5 rounded-2xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-white text-4xl shadow-lg">
                🏪
            </div>
            <h2 class="text-xl font-black text-gray-900 mb-2">Mwanzilishi wa Restaurant</h2>
            <p class="text-sm text-gray-500 mb-6 leading-relaxed">Anzisha mgahawa wako kwenye mfumo na simamia biashara yako kwa urahisi.</p>
            <span class="inline-block bg-purple-600 text-white font-bold py-2.5 px-6 rounded-xl text-sm shadow">
                Ona Maelezo →
            </span>
        </a>

        <!-- Mfanyakazi -->
        <a href="{% url 'signup_employee' %}" class="option-card block bg-white rounded-3xl shadow-md p-8 border-2 border-gray-100 text-center">
            <div class="w-20 h-20 mx-auto mb-5 rounded-2xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center text-white text-4xl shadow-lg">
                👨‍🍳
            </div>
            <h2 class="text-xl font-black text-gray-900 mb-2">Mfanyakazi wa Restaurant</h2>
            <p class="text-sm text-gray-500 mb-6 leading-relaxed">Waiter, chef, cashier, manager — jiunge na timu ya mgahawa wako.</p>
            <span class="inline-block bg-green-600 text-white font-bold py-2.5 px-6 rounded-xl text-sm shadow">
                Ona Maelekezo →
            </span>
        </a>

    </div>

    <p class="text-center text-sm text-gray-400 mt-10">
        Una akaunti tayari? <a href="{% url 'customer_login' %}" class="text-orange-600 font-bold hover:underline">Ingia hapa →</a>
    </p>
</div>

</body>
</html>''', encoding="utf-8")
print("[OK] signup/choice.html")

# ═══════════════════════════════════════════════════════════════
# 2. CUSTOMER SIGNUP
# ═══════════════════════════════════════════════════════════════
Path("templates/core/signup/customer.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f97316">
<title>Jisajili kama Mteja — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }</style>
</head>
<body class="min-h-screen p-4">

<div class="max-w-md mx-auto pt-6">

    <a href="{% url 'signup_choice' %}" class="inline-flex items-center gap-2 text-orange-600 font-bold mb-6 hover:underline">
        ← Rudi
    </a>

    <div class="bg-white rounded-3xl shadow-xl p-6 md:p-8">
        <div class="text-center mb-6">
            <div class="w-16 h-16 mx-auto mb-3 rounded-2xl bg-gradient-to-br from-orange-500 to-red-500 flex items-center justify-center text-white text-3xl shadow-lg">🛒</div>
            <h1 class="text-2xl font-black text-gray-900">Jisajili kama Mteja</h1>
            <p class="text-sm text-gray-500 mt-1">Dakika 1 tu — anza kuagiza papo hapo</p>
        </div>

        {% if messages %}{% for m in messages %}
        <div class="mb-3 p-3 rounded-xl bg-red-50 border border-red-200 text-red-800 text-sm">{{ m }}</div>
        {% endfor %}{% endif %}

        <form method="POST" class="space-y-4">
            {% csrf_token %}

            <div>
                <label class="block text-sm font-bold mb-1 text-gray-700">Jina la Mtumiaji *</label>
                <input type="text" name="username" required autofocus
                       value="{{ form_data.username|default:'' }}"
                       placeholder="mfano: juma_ali"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 transition">
                <p class="text-xs text-gray-400 mt-1">Herufi, namba, dot au underscore</p>
            </div>

            <div>
                <label class="block text-sm font-bold mb-1 text-gray-700">Jina Kamili *</label>
                <input type="text" name="full_name" required
                       value="{{ form_data.full_name|default:'' }}"
                       placeholder="mfano: Juma Ali"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 transition">
            </div>

            <div>
                <label class="block text-sm font-bold mb-1 text-gray-700">Neno la Siri *</label>
                <input type="password" name="password" required minlength="8"
                       placeholder="Angalau herufi 8"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 transition">
            </div>

            <div>
                <label class="block text-sm font-bold mb-1 text-gray-700">Rudia Neno la Siri *</label>
                <input type="password" name="password2" required minlength="8"
                       placeholder="Rudia neno la siri"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 transition">
            </div>

            <div>
                <label class="block text-sm font-bold mb-1 text-gray-700">Mawasiliano (si lazima)</label>
                <input type="text" name="contact"
                       value="{{ form_data.contact|default:'' }}"
                       placeholder="Simu au barua pepe"
                       class="w-full border-2 border-gray-300 rounded-xl px-4 py-3 focus:outline-none focus:border-orange-500 transition">
                <p class="text-xs text-gray-400 mt-1">Tutatumia kukutumia taarifa za oda</p>
            </div>

            <button type="submit" class="w-full bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white font-extrabold py-3.5 rounded-xl shadow-lg text-lg transition">
                Kamilisha Kujisajili →
            </button>

            <p class="text-xs text-center text-gray-400 pt-2">
                Kwa kujisajili, unakubali masharti yetu ya matumizi.
            </p>
        </form>
    </div>

    <p class="text-center text-sm text-gray-500 mt-6">
        Una akaunti tayari? <a href="{% url 'customer_login' %}" class="text-orange-600 font-bold hover:underline">Ingia →</a>
    </p>
</div>

</body>
</html>''', encoding="utf-8")
print("[OK] signup/customer.html")

# ═══════════════════════════════════════════════════════════════
# 3. OWNER INFO
# ═══════════════════════════════════════════════════════════════
Path("templates/core/signup/owner.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#9333ea">
<title>Mwanzilishi — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }</style>
</head>
<body class="min-h-screen p-4">

<div class="max-w-2xl mx-auto pt-6">

    <a href="{% url 'signup_choice' %}" class="inline-flex items-center gap-2 text-purple-600 font-bold mb-6 hover:underline">
        ← Rudi
    </a>

    <!-- Info Card -->
    <div class="bg-white rounded-3xl shadow-xl overflow-hidden mb-6">
        <div class="bg-gradient-to-br from-purple-600 to-indigo-700 p-6 text-white">
            <div class="w-16 h-16 mb-3 rounded-2xl bg-white/20 backdrop-blur-sm flex items-center justify-center text-3xl">🏪</div>
            <h1 class="text-2xl font-black mb-1">Mwanzilishi wa Restaurant</h1>
            <p class="text-purple-100 text-sm">Unda mgahawa wako kwenye mfumo wa MDS</p>
        </div>

        <div class="p-6">
            <div class="bg-purple-50 border border-purple-200 rounded-2xl p-4 mb-6">
                <p class="text-purple-900 leading-relaxed">
                    📞 <strong>Tafadhali wasiliana na wamiliki wa mfumo</strong> ili waweze kukuunganishia mgahawa wako. Muda wa majibu huwa ni <strong>ndani ya siku 1 ya kazi</strong>.
                </p>
            </div>

            <h3 class="font-black text-gray-900 mb-3">Wasiliana nasi kwa njia zifuatazo:</h3>

            <div class="space-y-3">
                <!-- WhatsApp -->
                <a href="https://wa.me/255661253815?text=Habari%2C%20nahitaji%20kuunganisha%20mgahawa%20wangu%20kwenye%20mfumo%20wa%20MDS"
                   target="_blank"
                   class="flex items-center gap-3 bg-green-50 hover:bg-green-100 border-2 border-green-200 rounded-2xl p-4 transition group">
                    <div class="w-12 h-12 rounded-xl bg-green-500 flex items-center justify-center text-white text-2xl flex-shrink-0">💬</div>
                    <div class="flex-1">
                        <p class="font-bold text-gray-900">WhatsApp</p>
                        <p class="text-sm text-gray-600">0661 253 815</p>
                    </div>
                    <span class="text-green-600 font-bold group-hover:translate-x-1 transition">→</span>
                </a>

                <!-- Phone -->
                <a href="tel:+255661253815"
                   class="flex items-center gap-3 bg-blue-50 hover:bg-blue-100 border-2 border-blue-200 rounded-2xl p-4 transition group">
                    <div class="w-12 h-12 rounded-xl bg-blue-500 flex items-center justify-center text-white text-2xl flex-shrink-0">📞</div>
                    <div class="flex-1">
                        <p class="font-bold text-gray-900">Simu ya Kawaida</p>
                        <p class="text-sm text-gray-600">0661 253 815</p>
                    </div>
                    <span class="text-blue-600 font-bold group-hover:translate-x-1 transition">→</span>
                </a>

                <!-- Email -->
                <a href="mailto:dominickmwenda99@gmail.com?subject=Nahitaji%20kuunganisha%20mgahawa%20kwenye%20MDS"
                   class="flex items-center gap-3 bg-orange-50 hover:bg-orange-100 border-2 border-orange-200 rounded-2xl p-4 transition group">
                    <div class="w-12 h-12 rounded-xl bg-orange-500 flex items-center justify-center text-white text-2xl flex-shrink-0">✉️</div>
                    <div class="flex-1 min-w-0">
                        <p class="font-bold text-gray-900">Barua Pepe</p>
                        <p class="text-sm text-gray-600 truncate">dominickmwenda99@gmail.com</p>
                    </div>
                    <span class="text-orange-600 font-bold group-hover:translate-x-1 transition">→</span>
                </a>
            </div>
        </div>
    </div>

    <!-- Preview -->
    {% if restaurants %}
    <div class="bg-white rounded-3xl shadow-xl p-6">
        <h3 class="font-black text-gray-900 mb-1 text-lg">Preview: Restaurant zinazotumia mfumo</h3>
        <p class="text-sm text-gray-500 mb-4">Baadhi ya migahawa inayotumia MDS tayari:</p>

        <div class="grid grid-cols-2 md:grid-cols-3 gap-3">
            {% for r in restaurants %}
            <div class="bg-gradient-to-br from-orange-50 to-red-50 rounded-2xl p-4 border border-orange-100">
                <div class="w-12 h-12 rounded-xl bg-white flex items-center justify-center text-2xl mb-2 shadow-sm">🍽️</div>
                <p class="font-bold text-gray-900 text-sm truncate">{{ r.name }}</p>
                <p class="text-xs text-gray-500 truncate">{{ r.region }}</p>
                <p class="text-xs text-gray-400 truncate">{{ r.get_category_display }}</p>
            </div>
            {% endfor %}
        </div>

        <p class="text-center text-sm text-gray-400 mt-4">
            Mgahawa wako unaweza kuwa hapa! <a href="mailto:dominickmwenda99@gmail.com" class="text-purple-600 font-bold">Wasiliana nasi →</a>
        </p>
    </div>
    {% endif %}

</div>

</body>
</html>''', encoding="utf-8")
print("[OK] signup/owner.html")

# ═══════════════════════════════════════════════════════════════
# 4. EMPLOYEE INFO
# ═══════════════════════════════════════════════════════════════
Path("templates/core/signup/employee.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#10b981">
<title>Mfanyakazi — MDS</title>
<script src="https://cdn.tailwindcss.com"></script>
<style>body { background: #f9fafb; font-family: system-ui, -apple-system, sans-serif; }</style>
</head>
<body class="min-h-screen flex items-center justify-center p-4">

<div class="max-w-md w-full">

    <a href="{% url 'signup_choice' %}" class="inline-flex items-center gap-2 text-green-600 font-bold mb-6 hover:underline">
        ← Rudi
    </a>

    <div class="bg-white rounded-3xl shadow-xl overflow-hidden">
        <div class="bg-gradient-to-br from-green-500 to-emerald-600 p-8 text-center text-white">
            <div class="w-20 h-20 mx-auto mb-3 rounded-2xl bg-white/20 backdrop-blur-sm flex items-center justify-center text-4xl">👨‍🍳</div>
            <h1 class="text-2xl font-black">Mfanyakazi wa Restaurant</h1>
        </div>

        <div class="p-6">
            <div class="bg-amber-50 border border-amber-200 rounded-2xl p-5 mb-6">
                <div class="flex items-start gap-3">
                    <span class="text-2xl">📢</span>
                    <p class="text-amber-900 leading-relaxed text-sm">
                        Tafadhali <strong>wasiliana na mwanzilishi wa mgahawa wako</strong> ili akupe ruhusa ya kuingia kwenye mfumo.
                    </p>
                </div>
            </div>

            <div class="space-y-2 text-sm text-gray-600 mb-6">
                <p>💡 Akaunti yako itaundwa na mmiliki au meneja wa mgahawa.</p>
                <p>💡 Utapata email au taarifa ya kuingia mara akaunti yako ikiwa tayari.</p>
            </div>

            <div class="flex flex-col sm:flex-row gap-3">
                <a href="{% url 'signup_choice' %}"
                   class="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-700 font-bold py-3 rounded-xl text-center transition">
                    ← Rudi Nyuma
                </a>
                <a href="{% url 'login' %}"
                   class="flex-1 bg-green-600 hover:bg-green-700 text-white font-bold py-3 rounded-xl text-center shadow transition">
                    Ingia kama Mfanyakazi →
                </a>
            </div>
        </div>
    </div>

</div>

</body>
</html>''', encoding="utf-8")
print("[OK] signup/employee.html")
