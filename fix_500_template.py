"""Safisha order_menu.html - hakikisha hakuna nested if zilizovunjika."""
from pathlib import Path
import re

p = Path("templates/core/order_menu.html")
c = p.read_text(encoding="utf-8")

# Badilisha image tag yoyote kuwa safi
pattern = re.compile(r'<img[^>]+src="\{\{\s*item\.image\.url\s*\}\}"[^>]*>', re.IGNORECASE)
if pattern.search(c):
    c = pattern.sub(
        '{% if item.image %}<img src="{{ item.image.url }}" class="w-full h-full object-cover">{% else %}<div class="w-full h-full flex items-center justify-center bg-yellow-50 text-4xl">🍽️</div>{% endif %}',
        c
    )
    p.write_text(c, encoding="utf-8")
    print("[OK] order_menu.html images cleaned")
else:
    print("[SKIP] No image pattern found or already clean")
