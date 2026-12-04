from pathlib import Path
import re

path = Path("templates/core/signup/customer.html")
content = path.read_text(encoding="utf-8")

# Reverse double-encoding (cp1252 -> utf-8)
try:
    fixed = content.encode('cp1252', errors='ignore').decode('utf-8', errors='ignore')
    if fixed and "ð" not in fixed and "â€" not in fixed:
        # Then convert non-ASCII to HTML entities
        result = []
        for c in fixed:
            if ord(c) > 127:
                result.append('&#{};'.format(ord(c)))
            else:
                result.append(c)
        content = ''.join(result)
        path.write_text(content, encoding="utf-8")
        print("[OK] Template imesafishwa (emojis -> HTML entities)")
except Exception as e:
    print("[WARN] " + str(e))

# Verify
final = path.read_text(encoding="utf-8")
bad = ['â€"', 'ðŸ', 'â†', 'Ã¢']
found = [b for b in bad if b in final]
if found:
    print("[WARN] Bado kuna corruption: " + ", ".join(found))
else:
    print("[OK] Template ni safi")