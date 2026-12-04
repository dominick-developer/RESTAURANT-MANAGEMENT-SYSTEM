"""Ongeza fields kwenye MenuItemForm."""
from pathlib import Path

p = Path("core/forms.py")
c = p.read_text(encoding="utf-8")

# Tafuta class MenuItemForm na uhakikishe fields zipo
if "ingredients" not in c:
    # Tafuta mstari wa fields = [...] ndani ya MenuItemForm
    import re
    pattern = re.compile(r'(class MenuItemForm.*?fields\s*=\s*\[)(.*?)(\])', re.DOTALL)
    def repl(m):
        return f"{m.group(1)}{m.group(2)}, 'ingredients', 'nutrition_info'{m.group(3)}"
    
    c = pattern.sub(repl, c, count=1)
    p.write_text(c, encoding="utf-8")
    print("[OK] MenuItemForm imeongezwa 'ingredients' na 'nutrition_info'")
else:
    print("[SKIP] Forms tayari zina fields hizi")
