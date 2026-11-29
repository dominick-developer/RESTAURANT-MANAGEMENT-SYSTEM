from pathlib import Path
p = Path("templates/core/login.html")
c = p.read_text(encoding="utf-8")
orig = c

# Badilisha credentials zote kwenye template kuwa za seed_demo
c = c.replace("admin@mds.co.tz / Password123!", "owner@demo.com / KukuWali2026!")
c = c.replace("owner@demo.com / Password123!", "owner@demo.com / KukuWali2026!")
c = c.replace("waiter@demo.com / Password123!", "waiter@demo.com / KukuWali2026!")
c = c.replace("manager@demo.com / Password123!", "manager@demo.com / KukuWali2026!")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] Login page credentials updated to KukuWali2026!")
else:
    print("[SKIP] No changes (credentials might already be correct)")
