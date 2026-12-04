from pathlib import Path
import re

path = Path("templates/core/customer/login.html")
content = path.read_text(encoding="utf-8")

# Tafuta <form> na inputs zote
print("=" * 70)
print("LOGIN FORM HTML")
print("=" * 70)

# Extract form block
form_match = re.search(r'<form[^>]*>.*?</form>', content, re.DOTALL)
if form_match:
    form_html = form_match.group(0)
    print(form_html)
    
    # Extract inputs
    print("\n" + "=" * 70)
    print("INPUT FIELDS:")
    inputs = re.findall(r'<input[^>]*>', form_html)
    for inp in inputs:
        print(f"  {inp}")
    
    # Check kama csrf_token ipo
    if "{% csrf_token %}" in form_html:
        print("\n✅ CSRF token ipo kwenye form")
    else:
        print("\n❌ CSRF token HAIPO kwenye form")
    
    # Check action
    action_match = re.search(r'action="([^"]*)"', form_match.group(0))
    if action_match:
        print(f"\n✅ Form action: {action_match.group(1)}")
    else:
        print(f"\n⚠️  Form action haipo (inaenda kwenye URL ya sasa)")
else:
    print("❌ Form haipatikani")
    
# Error display
print("\n" + "=" * 70)
print("ERROR DISPLAY:")
print("=" * 70)
error_block = re.search(r'\{% if (?:form\.errors|error|messages)[^%]*%\}.*?\{% endif %\}', content, re.DOTALL)
if error_block:
    print(error_block.group(0)[:500])
else:
    print("Hakuna error display block ya form.errors")