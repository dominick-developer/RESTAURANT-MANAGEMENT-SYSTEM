"""Ongeza sehemu za viungo na virutubisho kwenye MenuItem."""
from pathlib import Path

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# Tafuta class MenuItem na ongeza fields mpya
old_block = """    description_en = models.TextField(blank=True)
    description_sw = models.TextField(blank=True)
    image = models.ImageField(upload_to="menu/", blank=True, null=True)"""

new_block = """    description_en = models.TextField(blank=True)
    description_sw = models.TextField(blank=True)
    ingredients = models.TextField(blank=True, help_text="Viungo vya chakula hiki")
    nutrition_info = models.TextField(blank=True, help_text="Taarifa za virutubisho (mfano: Protini, Wanga)")
    image = models.ImageField(upload_to="menu/", blank=True, null=True)"""

if "ingredients = models.TextField" not in c:
    c = c.replace(old_block, new_block, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] Fields 'ingredients' na 'nutrition_info' zimeongezwa kwenye models.py")
else:
    print("[SKIP] Fields tayari zipo kwenye models.py")
