from pathlib import Path

p = Path("templates/core/signup/customer.html")
c = p.read_text(encoding="utf-8")

# ─── 1. Pre-fill full_name ───
old_name = 'value="{{ form_data.full_name|default:\'\' }}"'
new_name = 'value="{{ form_data.full_name|default:prefill.full_name|default:\'\' }}"'

if old_name in c:
    c = c.replace(old_name, new_name)
    print("[OK] full_name pre-fill")

# ─── 2. Pre-fill contact ───
old_contact = 'value="{{ form_data.contact|default:\'\' }}"'
new_contact = 'value="{{ form_data.contact|default:prefill.contact|default:\'\' }}"'

if old_contact in c:
    c = c.replace(old_contact, new_contact)
    print("[OK] contact pre-fill")

# ─── 3. Update banner text ───
old_banner = '''🛒 <strong>Umekaribia kuweka oda yako!</strong> Jisajili kwanza (dakika 1) ili kukamilisha oda.'''
new_banner = '''🛒 <strong>Hatua moja tu!</strong> Jisajili (dakika 1) ili kukamilisha oda yako. Taarifa zako zimejazwa tayari.'''

if old_banner in c:
    c = c.replace(old_banner, new_banner)
    print("[OK] banner text updated")

p.write_text(c, encoding="utf-8")
print("[OK] signup/customer.html saved")
