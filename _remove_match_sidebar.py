from pathlib import Path

p = Path("templates/_sidebar.html")
c = p.read_text(encoding="utf-8")
orig = c

# Ondoa link ya Mechi
old = '''        <a href="{% url 'owner_matches' %}" class="nav-link">
            <span>🏆</span> Mechi (AFCON)
        </a>'''

if old in c:
    c = c.replace(old, "")
    p.write_text(c, encoding="utf-8")
    print("[OK] 'Mechi (AFCON)' removed from sidebar")
else:
    print("[SKIP] Sidebar link not found")
