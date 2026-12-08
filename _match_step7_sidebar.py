from pathlib import Path

p = Path("templates/_sidebar.html")
c = p.read_text(encoding="utf-8")

if "matches_list" in c:
    print("[SKIP] Match Day already in sidebar")
    raise SystemExit(0)

# Ongeza kwenye sehemu ya "Usimamizi" (OWNER/MANAGER)
old = '''        <a href="{% url 'tables_view' %}" class="nav-link">
            <span>🪑</span> Meza & QR
        </a>'''

new = '''        <a href="{% url 'tables_view' %}" class="nav-link">
            <span>🪑</span> Meza & QR
        </a>
        <a href="{% url 'owner_matches' %}" class="nav-link">
            <span>🏆</span> Mechi (AFCON)
        </a>'''

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] Match Day added to sidebar")
else:
    print("[WARN] Sidebar anchor not found — ongeza manually")
