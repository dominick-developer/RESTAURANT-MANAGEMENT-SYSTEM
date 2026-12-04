"""Fix order_menu.html: guard logos na picha zisivunje ukurasa."""
from pathlib import Path

p = Path("templates/core/order_menu.html")
c = p.read_text(encoding="utf-8")
orig = c

# 1) Guard kwa Logo ya Mgahawa
if "restaurant.logo.url" in c and "{% if restaurant.logo %}" not in c:
    c = c.replace(
        'src="{{ restaurant.logo.url }}"',
        'src="{% if restaurant.logo %}{{ restaurant.logo.url }}{% endif %}"'
    )
    print("[OK] Logo guard added")

# 2) Guard kwa Picha ya Chakula (kama fixer ya awali haikuifanya vizuri)
import re
PAT_IMG = re.compile(r'<img\s+src="\{\{\s*item\.image\.url\s*\}\}"([^>]*)>', re.IGNORECASE)
if PAT_IMG.search(c):
    def repl(m):
        attrs = m.group(1)
        return (
            '{% if item.image %}\n'
            '    <img src="{{ item.image.url }}"' + attrs + '>\n'
            '{% else %}\n'
            '    <div class="menu-img-placeholder" style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;font-size:2.5rem;background:#fef3c7;">🍽️</div>\n'
            '{% endif %}'
        )
    c = PAT_IMG.sub(repl, c)
    print("[OK] Menu item images guarded")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] order_menu.html saved")
else:
    print("[SKIP] No changes needed or pattern not found")
