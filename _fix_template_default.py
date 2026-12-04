from pathlib import Path

p = Path("templates/core/signup/customer.html")
c = p.read_text(encoding="utf-8")
orig = c

# Fix 1: line 39 — replace broken default chain
broken = '''<input type="hidden" name="next" value="{{ request.GET.next|default:request.POST.next|default: }}">'''
fixed = '''{% if request.GET.next %}<input type="hidden" name="next" value="{{ request.GET.next }}">{% elif request.POST.next %}<input type="hidden" name="next" value="{{ request.POST.next }}">{% endif %}'''

if broken in c:
    c = c.replace(broken, fixed, 1)
    print("[OK] Fixed broken default chain (line 39)")
elif 'value="{{ request.GET.next|default:request.POST.next|default: }}"' in c:
    c = c.replace('value="{{ request.GET.next|default:request.POST.next|default: }}"', "")
    print("[OK] Removed broken input (fallback)")
else:
    print("[WARN] Pattern not found — angalia template manually")

# Fix 2: contact pre-fill (line iliyo na prefill.contact)
broken_contact = 'value="{{ form_data.contact|default:prefill.contact|default:\'\' }}"'
fixed_contact = 'value="{{ form_data.contact|default:prefill.contact }}"'

if broken_contact in c:
    c = c.replace(broken_contact, fixed_contact, 1)
    print("[OK] Fixed contact pre-fill")

# Fix 3: full_name pre-fill
broken_name = 'value="{{ form_data.full_name|default:prefill.full_name|default:\'\' }}"'
fixed_name = 'value="{{ form_data.full_name|default:prefill.full_name }}"'

if broken_name in c:
    c = c.replace(broken_name, fixed_name, 1)
    print("[OK] Fixed full_name pre-fill")

# Fix 4: username pre-fill
broken_user = "value=\"{{ form_data.username|default:'' }}\""
fixed_user = 'value="{{ form_data.username|default:"" }}"'

if broken_user in c:
    c = c.replace(broken_user, fixed_user, 1)
    print("[OK] Fixed username pre-fill")

if c != orig:
    p.write_text(c, encoding="utf-8")
    print("[OK] signup/customer.html saved")
else:
    print("[WARN] Hakuna mabadiliko - angalia template manually")
