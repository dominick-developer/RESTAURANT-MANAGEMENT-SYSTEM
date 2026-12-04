"""Hakikisha order_menu.html inasoma picha halisi kutoka Cloudinary."""
from pathlib import Path

p = Path("templates/core/order_menu.html")
c = p.read_text(encoding="utf-8")

# Hakikisha kuna {% if item.image %} na {{ item.image.url }}
# (Hii ni kwa usalama tu, ikiwa script za awali ziliharibu)
if "{{ item.image.url }}" not in c:
    print("[WARN] Template haina {{ item.image.url }}. Inahitaji kuandikwa upya.")
else:
    print("[OK] Template iko sahihi. Picha zitatokea punde tu database ikipata picha.")
