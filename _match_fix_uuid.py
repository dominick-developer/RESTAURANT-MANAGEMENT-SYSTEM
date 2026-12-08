from pathlib import Path
import re

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# Ongeza UUID kwa MatchEvent
if "class MatchEvent(models.Model):" in c:
    # Tafuta class MatchEvent na ongeza id field
    old = 'class MatchEvent(models.Model):\n    """Mechi ya mpira ambayo mgahawa unaonyesha."""\n    SPORTS = ['
    new = 'class MatchEvent(models.Model):\n    """Mechi ya mpira ambayo mgahawa unaonyesha."""\n    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)\n    SPORTS = ['

    if 'id = models.UUIDField' not in c.split("class MatchEvent")[1].split("class ")[0]:
        if old in c:
            c = c.replace(old, new, 1)
            print("[OK] MatchEvent.id → UUID")
        else:
            # Pattern tofauti — tumia regex
            pattern = re.compile(
                r'(class MatchEvent\(models\.Model\):.*?\n)(    SPORTS = \["""".*?"""",\])',
                re.DOTALL
            )
            def repl(m):
                return m.group(1) + '    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)\n' + m.group(2)
            c2 = pattern.sub(repl, c, count=1)
            if c2 != c:
                c = c2
                print("[OK] MatchEvent.id → UUID (regex)")
            else:
                print("[WARN] Pattern not matched — ongeza UUID manually")
    else:
        print("[SKIP] MatchEvent already has UUID")
else:
    print("[ERR] MatchEvent class not found")

# Ongeza UUID kwa TableReservation pia
if "class TableReservation(models.Model):" in c:
    block = c.split("class TableReservation(models.Model):")[1].split("class ")[0]
    if "id = models.UUIDField" not in block:
        # Ongeza baada ya class definition
        c = c.replace(
            'class TableReservation(models.Model):\n    """Reservation ya meza kwa mechi."""',
            'class TableReservation(models.Model):\n    """Reservation ya meza kwa mechi."""\n    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)',
            1,
        )
        print("[OK] TableReservation.id → UUID")

# Ongeza UUID kwa MatchDayMenu pia
if "class MatchDayMenu(models.Model):" in c:
    block = c.split("class MatchDayMenu(models.Model):")[1].split("class ")[0]
    if "id = models.UUIDField" not in block:
        c = c.replace(
            'class MatchDayMenu(models.Model):\n    """Menu maalum ya siku ya mechi (finger foods, drinks, combos)."""',
            'class MatchDayMenu(models.Model):\n    """Menu maalum ya siku ya mechi (finger foods, drinks, combos)."""\n    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)',
            1,
        )
        print("[OK] MatchDayMenu.id → UUID")

p.write_text(c, encoding="utf-8")
print("[OK] models.py saved")
