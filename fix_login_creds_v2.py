from pathlib import Path
p = Path("templates/core/login.html")
c = p.read_text(encoding="utf-8")
orig = c

# Badilisha Password123! -> KukuWali2026! (kila mahali)
c = c.replace("/ Password123!", "/ KukuWali2026!")

# Badilisha admin@mds.co.tz -> owner@demo.com (kama ipo)
c = c.replace("admin@mds.co.tz", "owner@demo.com")

# Badilisha "Platform Admin" -> "Owner" kwenye mstari wa kwanza
c = c.replace("(Platform Admin)", "(Owner)")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] Login template credentials updated")
else:
    print("[SKIP] Hakuna mabadiliko (labda imeshafanyika)")
