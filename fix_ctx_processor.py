from pathlib import Path
p = Path("config/settings.py")
c = p.read_text(encoding="utf-8")

if "core.context_processors.user_role" in c:
    print("[SKIP] user_role already in settings")
else:
    if '"core.context_processors.notifications"' in c:
        c = c.replace(
            '"core.context_processors.notifications"',
            '"core.context_processors.notifications",\n                "core.context_processors.user_role"',
            1,
        )
        p.write_text(c, encoding="utf-8")
        print("[OK] user_role context processor added")
    else:
        print("[WARN] Anchor not found — ongeza mwenyewe kwenye TEMPLATES context_processors")
