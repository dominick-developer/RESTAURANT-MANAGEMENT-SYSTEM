from pathlib import Path

p = Path("templates/landing/landing.html")
c = p.read_text(encoding="utf-8")
orig = c

# Ondoa link ya Matches
c = c.replace('            <a href="{% url \'matches_list\' %}">⚽ Matches</a>\n', "")
c = c.replace('            <a href="{% url \'matches_list\' %}">⚽ Matches</a>', "")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] Matches link removed from landing navbar")
else:
    print("[SKIP] Link not found")
