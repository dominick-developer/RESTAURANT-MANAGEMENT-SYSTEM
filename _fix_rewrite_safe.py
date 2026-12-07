from pathlib import Path
import re

p = Path("templates/landing/landing.html")
c = p.read_text(encoding="utf-8")

replacements = [
    (r'From QR ordering to kitchen management[^<]*', 
     'From QR ordering to kitchen management, cashier operations and business analytics - all in one platform.'),
    (r'Customers scan and order from their phones[^<]*', 
     'Customers scan and order from their phones - no app needed.'),
    (r'Cash, mobile money and card payments[^<]*', 
     'Cash, mobile money and card payments - verified server-side.'),
    (r'From QR scan to served meal[^<]*', 
     'From QR scan to served meal - everything synchronized in real time.'),
]

for pattern, replacement in replacements:
    c = re.sub(pattern, replacement, c)

p.write_text(c, encoding="utf-8")
print("[OK] Rewrote 4 descriptions (using hyphen '-' instead of em-dash)")
