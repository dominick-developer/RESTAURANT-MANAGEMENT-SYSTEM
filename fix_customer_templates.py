from pathlib import Path

# register.html
Path("templates/core/customer/register.html").write_text('''{% extends "base.html" %}
{% block title %}Jisajili{% endblock %}
{% block body %}
<div class="max-w-md mx-auto bg-white min-h-screen p-6">
    <h1 class="text-2xl font-extrabold mb-2">Karibu!</h1>
    <p class="text-gray-600 mb-6">Jisajili kufuatilia oda zako na kupata points.</p>

    {% if messages %}{% for m in messages %}
    <div class="mb-3 p-3 rounded-lg {% if m.tags == 'error' %}bg-red-50 text-red-800{% else %}bg-green-50 text-green-800{% endif %}">{{ m }}</div>
    {% endfor %}{% endif %}

    <form method="POST" class="space-y-4">
        {% csrf_token %}
        <div><label class="block text-sm font-bold mb-1">Jina Kamili</label>
        <input type="text" name="full_name" required class="w-full border-2 rounded-lg px-4 py-3" placeholder="Juma Ali"></div>
        <div><label class="block text-sm font-bold mb-1">Namba ya Simu</label>
        <input type="tel" name="phone" required class="w-full border-2 rounded-lg px-4 py-3" placeholder="0712345678"></div>
        <div><label class="block text-sm font-bold mb-1">Password</label>
        <input type="password" name="password" required minlength="8" class="w-full border-2 rounded-lg px-4 py-3" placeholder="Angalau herufi 8"></div>
        <button type="submit" class="w-full bg-orange-500 text-white font-bold py-3 rounded-xl">Jisajili</button>
    </form>
    <p class="text-center text-sm mt-6">Una akaunti? <a href="{% url 'customer:customer_login' %}" class="text-orange-600 font-bold">Ingia</a></p>
</div>
{% endblock %}''', encoding="utf-8")
print("[OK] register.html")

# login.html
Path("templates/core/customer/login.html").write_text('''{% extends "base.html" %}
{% block title %}Ingia{% endblock %}
{% block body %}
<div class="max-w-md mx-auto bg-white min-h-screen p-6">
    <h1 class="text-2xl font-extrabold mb-2">Karibu Tena</h1>
    <p class="text-gray-600 mb-6">Ingia kuona oda zako na points.</p>

    {% if messages %}{% for m in messages %}
    <div class="mb-3 p-3 rounded-lg {% if m.tags == 'error' %}bg-red-50 text-red-800{% else %}bg-green-50 text-green-800{% endif %}">{{ m }}</div>
    {% endfor %}{% endif %}

    <form method="POST" class="space-y-4">
        {% csrf_token %}
        <div><label class="block text-sm font-bold mb-1">Namba ya Simu</label>
        <input type="tel" name="phone" required class="w-full border-2 rounded-lg px-4 py-3" placeholder="0712345678"></div>
        <div><label class="block text-sm font-bold mb-1">Password</label>
        <input type="password" name="password" required class="w-full border-2 rounded-lg px-4 py-3"></div>
        <button type="submit" class="w-full bg-orange-500 text-white font-bold py-3 rounded-xl">Ingia</button>
    </form>
    <p class="text-center text-sm mt-6">Huna akaunti? <a href="{% url 'customer:customer_register' %}" class="text-orange-600 font-bold">Jisajili</a></p>
</div>
{% endblock %}''', encoding="utf-8")
print("[OK] login.html")

# profile.html
Path("templates/core/customer/profile.html").write_text('''{% extends "base.html" %}
{% block title %}Wasifu{% endblock %}
{% block body %}
<div class="max-w-md mx-auto bg-white min-h-screen p-6">
    <h1 class="text-2xl font-extrabold mb-2">Wasifu Wako</h1>
    <p class="text-gray-600 mb-6">{{ request.user.full_name }} &middot; {{ request.user.phone }}</p>

    {% if messages %}{% for m in messages %}
    <div class="mb-3 p-3 rounded-lg bg-green-50 text-green-800">{{ m }}</div>
    {% endfor %}{% endif %}

    <form method="POST" class="space-y-4">
        {% csrf_token %}
        <div><label class="block text-sm font-bold mb-1">Jina</label>
        <input type="text" name="full_name" value="{{ request.user.full_name }}" class="w-full border-2 rounded-lg px-4 py-3"></div>
        <div><label class="block text-sm font-bold mb-1">Email</label>
        <input type="email" name="email" value="{{ request.user.email }}" class="w-full border-2 rounded-lg px-4 py-3"></div>
        <div><label class="block text-sm font-bold mb-1">Birthday (hiari)</label>
        <input type="date" name="birthday" value="{{ request.user.birthday|date:'Y-m-d' }}" class="w-full border-2 rounded-lg px-4 py-3"></div>
        <div class="flex items-center gap-2">
            <input type="checkbox" name="notif_transactional" {% if request.user.notif_transactional %}checked{% endif %}>
            <label class="text-sm">Pokea notifications za oda</label>
        </div>
        <button type="submit" class="w-full bg-orange-500 text-white font-bold py-3 rounded-xl">Hifadhi</button>
    </form>
    <form method="POST" action="{% url 'customer:customer_logout' %}" class="mt-4">{% csrf_token %}
        <button type="submit" class="w-full text-red-600 font-bold py-2">Toka</button>
    </form>
</div>
{% endblock %}''', encoding="utf-8")
print("[OK] profile.html")
