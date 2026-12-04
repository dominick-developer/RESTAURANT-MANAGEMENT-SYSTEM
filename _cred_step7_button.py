from pathlib import Path

p = Path("templates/core/order_confirmation.html")
c = p.read_text(encoding="utf-8")

if "rate_order" in c:
    print("[SKIP] Rating button already on order_confirmation")
    raise SystemExit(0)

# Tafuta order summary na ongeza button baada ya "Fuatilia"
anchor = "📍 FUATILIA OMBI LANGU"
if anchor not in c:
    anchor = "Fuatilia Oda"

if anchor in c:
    # Tafuta mwisho wa link
    idx = c.find(anchor)
    # Find the closing </a>
    end = c.find("</a>", idx)
    if end > 0:
        end += 4
        rating_block = '''

    {% if order.status == "COMPLETED" and not order.rating %}
    <a href="{% url 'rate_order' order_id=order.id %}"
       class="block w-full mt-3 bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600 text-white font-extrabold py-4 px-6 rounded-xl shadow-lg transition text-center">
        ⭐ TOA MAONI YAKO
    </a>
    <p class="text-xs text-gray-500 text-center mt-2">Maoni yako yanasaidia kuboresha huduma</p>
    {% endif %}'''
        c = c[:end] + rating_block + c[end:]
        p.write_text(c, encoding="utf-8")
        print("[OK] Rating button added to order_confirmation.html")
    else:
        print("[WARN] </a> closing tag not found")
else:
    print("[WARN] Anchor not found — ongeza manually")
