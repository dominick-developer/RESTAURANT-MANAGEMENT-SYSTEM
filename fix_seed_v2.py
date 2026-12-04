"""Sasisha seed_demo ili kubadilisha vyakula vilivyopo."""

from pathlib import Path

p = Path("core/management/commands/seed_demo.py")
c = p.read_text(encoding="utf-8")

old_loop = """            for item_name, price, stn, prep in items:
                MenuItem.objects.get_or_create(
                    restaurant=r, category=cat, name_en=item_name,
                    defaults=dict(
                        name_sw=item_name,
                        price=Decimal(price),
                        prep_minutes=prep,
                        station=stn,
                        availability="AVAILABLE",
                        active=True,
                        description_en=f"Chakula kitamu cha {item_name}, kilichopikwa kwa ustadi mkubwa.",
                        ingredients="Nyama/Mboga, Vitunguu, Mafuta ya kupikia, Chumvi, Viungo vya asili.",
                        nutrition_info="Protini: 25g, Wanga: 40g, Mafuta: 15g, Kalori: 450 kcal"
                    ),
                )"""

new_loop = """            for item_name, price, stn, prep in items:
                item, created = MenuItem.objects.get_or_create(
                    restaurant=r, category=cat, name_en=item_name,
                    defaults=dict(
                        name_sw=item_name,
                        price=Decimal(price),
                        prep_minutes=prep,
                        station=stn,
                        availability="AVAILABLE",
                        active=True,
                    ),
                )
                # Sasisha taarifa hizi kila deploy ili ziwe sawa
                item.description_en = f"Chakula kitamu cha {item_name}, kilichopikwa kwa ustadi mkubwa."
                item.ingredients = "Nyama/Mboga, Vitunguu, Mafuta ya kupikia, Chumvi, Viungo vya asili vya Tanzania."
                item.nutrition_info = "Protini: 25g, Wanga: 40g, Mafuta: 15g, Kalori: 450 kcal"
                item.save()"""

if "item, created = MenuItem.objects.get_or_create" not in c:
    c = c.replace(old_loop, new_loop, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] seed_demo.py imesasishwa ili kubadilisha vyakula vya zamani.")
else:
    print("[SKIP] seed_demo.py tayari ina mabadiliko haya.")
