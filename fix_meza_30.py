"""Update seed_demo for 30 tables + clean legacy."""
from pathlib import Path

p = Path("core/management/commands/seed_demo.py")
c = p.read_text(encoding="utf-8")

old = (
    '    def _areas_and_tables(self, r):\n'
    '        area, _ = DiningArea.objects.get_or_create(restaurant=r, name="Main Hall")\n'
    '        vip, _ = DiningArea.objects.get_or_create(restaurant=r, name="VIP Section")\n'
    '        tables = [\n'
    '            ("T1", 4, area), ("T2", 4, area), ("T3", 4, area),\n'
    '            ("T4", 6, area), ("T5", 6, area), ("T6", 2, area),\n'
    '            ("VIP1", 8, vip), ("VIP2", 10, vip),\n'
    '        ]\n'
    '        for label, cap, ar in tables:\n'
    '            t, _ = RestaurantTable.objects.get_or_create(\n'
    '                restaurant=r, label=label,\n'
    '                defaults=dict(area=ar, capacity=cap, status="AVAILABLE"),\n'
    '            )\n'
    '            TableQrToken.objects.get_or_create(table=t)'
)

new = (
    '    def _areas_and_tables(self, r):\n'
    '        area, _ = DiningArea.objects.get_or_create(restaurant=r, name="Main Hall")\n'
    '        vip, _ = DiningArea.objects.get_or_create(restaurant=r, name="VIP Section")\n'
    '\n'
    '        # Safisha meza za awali (T1-T6, VIP1-VIP2) zisizo na sessions\n'
    '        LEGACY = ["T1", "T2", "T3", "T4", "T5", "T6", "VIP1", "VIP2"]\n'
    '        for label in LEGACY:\n'
    '            t = RestaurantTable.objects.filter(restaurant=r, label=label).first()\n'
    '            if t and not t.sessions.exists():\n'
    '                t.delete()\n'
    '\n'
    '        # Meza 30: T01-T20 Main Hall, V01-V10 VIP\n'
    '        tables = []\n'
    '        for i in range(1, 21):\n'
    '            cap = 4 if i <= 10 else (6 if i <= 15 else 8)\n'
    '            tables.append((f"T{i:02d}", cap, area))\n'
    '        for i in range(1, 11):\n'
    '            tables.append((f"V{i:02d}", 8, vip))\n'
    '\n'
    '        for label, cap, ar in tables:\n'
    '            t, _ = RestaurantTable.objects.get_or_create(\n'
    '                restaurant=r, label=label,\n'
    '                defaults=dict(area=ar, capacity=cap, status="AVAILABLE"),\n'
    '            )\n'
    '            TableQrToken.objects.get_or_create(table=t)'
)

if new.strip() in c:
    print("[SKIP] _areas_and_tables already updated for 30 tables")
elif old in c:
    p.write_text(c.replace(old, new, 1), encoding="utf-8")
    print("[OK] seed_demo.py updated: 30 tables")
else:
    print("[WARN] pattern not found — inspect seed_demo.py manually")
