from pathlib import Path

p = Path("templates/landing/landing.html")
c = p.read_text(encoding="utf-8")

if "matches_list" in c:
    print("[SKIP] Matches link already in landing navbar")
    raise SystemExit(0)

# Tafuta nav links na ongeza "Mechi" baada ya "Restaurants"
old = '<a href="{% url \'restaurants_list\' %}">Restaurants</a>'
new = '<a href="{% url \'restaurants_list\' %}">Restaurants</a>\n            <a href="{% url \'matches_list\' %}">⚽ Matches</a>'

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] Matches link added to landing navbar")
else:
    print("[WARN] Navbar anchor not found")
