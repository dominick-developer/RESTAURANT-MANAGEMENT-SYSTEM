"""Safisha order_menu.html: ondoa duplicate {% if item.image %} na {% endif %} zisizohitajika."""
from pathlib import Path
import re

p = Path("templates/core/order_menu.html")
c = p.read_text(encoding="utf-8")

# 1. Ondoa duplicate {% if item.image %} (kama zipo mbili mfululizo)
c = re.sub(r'(\{%\s*if\s+item\.image\s*%\})\s*\n\s*\{%\s*if\s+item\.image\s*%\}', r'\1', c)

# 2. Ondoa duplicate {% endif %} (kama zipo mbili mfululizo)
c = re.sub(r'(\{%\s*endif\s*%\})\s*\n\s*\{%\s*endif\s*%\}', r'\1', c)

# 3. Hakikisha hakuna nafasi tupu isiyo ya lazima kati ya tags
c = c.replace('{% endif %}\n        {% endif %}', '{% endif %}')

p.write_text(c, encoding="utf-8")
print("[OK] order_menu.html imesafishwa (duplicate tags zimeondolewa).")
