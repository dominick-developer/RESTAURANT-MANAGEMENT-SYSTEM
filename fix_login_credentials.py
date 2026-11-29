from pathlib import Path
import re

p = Path("templates/core/login.html")
c = p.read_text(encoding="utf-8")
orig = c

# Badilisha block yote ya demo credentials
# Tafuta kuanzia "<p><strong>admin@mds" hadi mwisho wa block
old_block_pattern = re.compile(
    r'<p><strong>admin@mds\.co\.tz</strong>.*?(?=</div>|</section>|</div>\s*</div>)',
    re.DOTALL
)

new_block = '''<p><strong>owner@demo.com</strong> / KukuWali2026! <span class="text-blue-500 font-sans">(Owner)</span></p>
                    <p><strong>manager@demo.com</strong> / KukuWali2026! <span class="text-blue-500 font-sans">(Manager)</span></p>
                    <p><strong>waiter@demo.com</strong> / KukuWali2026! <span class="text-blue-500 font-sans">(Waiter)</span></p>
                    <p><strong>chef@demo.com</strong> / KukuWali2026! <span class="text-blue-500 font-sans">(Chef)</span></p>
                    <p><strong>cashier@demo.com</strong> / KukuWali2026! <span class="text-blue-500 font-sans">(Cashier)</span></p>
                    '''

if old_block_pattern.search(c):
    c = old_block_pattern.sub(new_block, c, count=1)
    print("[OK] Demo credentials block updated (block match)")
else:
    # Fallback: replace each line individually
    replacements = [
        ("admin@mds.co.tz</strong> / Password123!", "owner@demo.com</strong> / KukuWali2026!"),
        ("owner@demo.com</strong> / Password123!", "owner@demo.com</strong> / KukuWali2026!"),
        ("waiter@demo.com</strong> / Password123!", "waiter@demo.com</strong> / KukuWali2026!"),
        ("/ Password123!", "/ KukuWali2026!"),
    ]
    for old, new in replacements:
        if old in c:
            c = c.replace(old, new)
            print(f"[OK] Replaced: {old[:40]}...")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("\n[OK] templates/core/login.html imehifadhiwa")
else:
    print("\n[WARN] Hakuna mabadiliko - angalia block manually")
