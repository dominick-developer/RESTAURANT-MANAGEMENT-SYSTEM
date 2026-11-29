from pathlib import Path
p = Path("config/settings.py")
c = p.read_text(encoding="utf-8")

if "core.context_processors.user_role" in c:
    print("[SKIP] Already registered")
else:
    anchor = '"core.context_processors.notifications"'
    if anchor in c:
        c = c.replace(
            anchor,
            anchor + ',\n                "core.context_processors.user_role"',
            1,
        )
        p.write_text(c, encoding="utf-8")
        print("[OK] user_role added to context processors")
    else:
        print("[WARN] Anchor not found — ongeza mwenyewe kwenye TEMPLATES context_processors")
