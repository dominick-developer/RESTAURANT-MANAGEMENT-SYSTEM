from pathlib import Path
import re

p = Path("core/urls.py")
c = p.read_text(encoding="utf-8")
orig = c

# Ondoa block ya Match Day URLs
pattern = re.compile(
    r'\s*# ═══ Match Day Mode ═══.*?(?=\n\]|\n    #)',
    re.DOTALL
)

c = pattern.sub("", c)

# Ondoa import ya views_match_day
c = c.replace("from . import views, views_match_day,", "from . import views,")
c = c.replace("from . import landing_views, views_match_day", "from . import landing_views")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] Match Day URLs removed from core/urls.py")
else:
    print("[SKIP] No Match Day URLs found")
