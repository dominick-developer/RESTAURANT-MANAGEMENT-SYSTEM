from pathlib import Path
p = Path("templates/core/customer/login.html")
p.write_text('''{% extends "base.html" %}
{% block title %}Ingia — {{ block.super }}{% endblock %}
{% block body %}
<div class="max-w-md mx-auto bg-white min-h-screen p-6">
    <h1 class="text-2xl font-extrabold mb-2">Karibu Tena</h1>
    <p class="text-gray-600 mb-6">Ingia kuona oda zako na points.</p>

    {% if messages %}
        {% for m in messages %}
            <div class="mb-3 p-3 rounded-lg {% if m.tags == 'error' %}bg-red-50 text-red-800{% else %}bg-green-50 text-green-800{% endif %}">{{ m }}</div>
        {% endfor %}
    {% endif %}

    <form method="POST" class="space-y-4">
        {% csrf_token %}
        <div>
            <label class="block text-sm font-bold mb-1">Namba ya Simu</label>
            <input type="tel" name="phone" required class="w-full border-2 rounded-lg px-4 py-3" placeholder="0712345678">
        </div>
        <div>
            <label class="block text-sm font-bold mb-1">Password</label>
            <input type="password" name="password" required class="w-full border-2 rounded-lg px-4 py-3">
        </div>
        <button type="submit" class="w-full bg-orange-500 text-white font-bold py-3 rounded-xl">Ingia</button>
    </form>

    <p class="text-center text-sm mt-6">
        Huna akaunti? <a href="{% url 'customer:customer_register' %}" class="text-orange-600 font-bold">Jisajili</a>
    </p>
</div>
{% endblock %}''', encoding="utf-8")
print("[OK] login.html")
