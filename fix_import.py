import re

path = "core/views.py"
content = open(path, encoding="utf-8").read()

# Check kama tayari ipo
if "from .audit import log_action" in content.split("\n\n")[0] if "\n\n" in content else "":
    print("SKIP: import tayari ipo juu ya views.py")
else:
    # Tafuta mstari wa "from .models import (" (block ya import ya models)
    # na uongeze import ya log_action mara moja juu yake
    
    # Strategy: tafuta line ya kwanza "from .models import" na uweke kabla yake
    lines = content.split("\n")
    insert_index = None
    
    for i, line in enumerate(lines[:60]):  # Angalia first 60 lines tu
        if line.strip().startswith("from .models import"):
            insert_index = i
            break
    
    if insert_index is not None:
        lines.insert(insert_index, "from .audit import log_action  # Global import kwa views zote")
        content = "\n".join(lines)
        open(path, "w", encoding="utf-8").write(content)
        print(f"OK: import ya log_action imeongezwa kwenye line {insert_index + 1}")
    else:
        print("WARN: Sikupata 'from .models import' – angalia views.py manually")
        print("     Itabidi uongeze 'from .audit import log_action' mwenyewe juu ya faili")