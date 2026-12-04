"""Badilisha rangi ya vitufe vya menu kuwa Orange."""
from pathlib import Path

p = Path("templates/core/order_menu.html")
c = p.read_text(encoding="utf-8")

# 1. Kitufe cha "Ongeza" (Kadi)
c = c.replace(
    'class="bg-blue-600 text-white px-5 py-2 rounded-lg text-sm font-bold hover:bg-blue-700 transition shadow-md"',
    'class="bg-orange-500 text-white px-5 py-2 rounded-lg text-sm font-bold hover:bg-orange-600 transition shadow-md"'
)

# 2. Kitufe cha "AGIZA SASA" (Kwenye Modal)
c = c.replace(
    'class="w-2/3 bg-green-600 text-white font-extrabold px-4 py-3 rounded-lg hover:bg-green-700 transition shadow-lg text-lg"',
    'class="w-2/3 bg-orange-500 text-white font-extrabold px-4 py-3 rounded-lg hover:bg-orange-600 transition shadow-lg text-lg"'
)

# 3. Kitufe cha "PREVIEW" (Kibadilishwe rangi kuwa ya kahawia/orange kidogo)
c = c.replace(
    'class="text-blue-600 font-bold text-sm hover:text-blue-800 flex items-center gap-1 transition"',
    'class="text-orange-600 font-bold text-sm hover:text-orange-800 flex items-center gap-1 transition"'
)

p.write_text(c, encoding="utf-8")
print("[OK] Rangi za vitufe kwenye order_menu.html zimebadilishwa kuwa Orange.")
