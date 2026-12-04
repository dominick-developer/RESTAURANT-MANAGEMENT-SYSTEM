from pathlib import Path
Path("templates/core/customer_app/placeholder.html").write_text('''{% load static %}
<!DOCTYPE html>
<html lang="sw">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ title }} — MDS App</title>
<script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen flex flex-col">

<header class="bg-white shadow-sm p-4 flex items-center gap-3">
    <a href="{% url 'customer_app:dashboard' %}" class="text-orange-600 font-bold">←</a>
    <h1 class="font-extrabold text-gray-900">{{ title }}</h1>
</header>

<main class="flex-1 flex flex-col items-center justify-center p-8 text-center">
    <div class="text-8xl mb-6">{{ icon }}</div>
    <h2 class="text-2xl font-black text-gray-900 mb-3">{{ title }}</h2>
    <p class="text-gray-600 max-w-sm mb-6">{{ description }}</p>
    <span class="inline-block bg-orange-100 text-orange-700 font-bold text-sm px-4 py-2 rounded-full">
        🚧 Inakuja hivi karibuni
    </span>
    <a href="{% url 'customer_app:dashboard' %}" class="mt-8 text-orange-600 font-bold text-sm hover:underline">
        ← Rudi Nyumbani
    </a>
</main>

</body>
</html>''', encoding="utf-8")
print("[OK] placeholder.html")
