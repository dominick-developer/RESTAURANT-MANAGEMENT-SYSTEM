import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

# Kagua view
with open("core/views.py", encoding="utf-8") as f:
    content = f.read()

# Kagua kama view ni mpya (method_data)
if "method_data" in content and "def payment_config" in content:
    print("✅ View ni SAHIHI (inatuma methods as list of dicts)")
elif "configs = {c.method" in content:
    print("⚠️  View ni YA ZAMANI (inatuma configs as dict)")
    print("   Lakini template mpya inatumia methods pekee - itafanya kazi pia")
else:
    print("❓ View haijulikani")

print()
print("Templatetag check...")
with open("templates/core/payment_config.html", encoding="utf-8") as f:
    tpl = f.read()
    with_count = tpl.count("{% with")
    endwith_count = tpl.count("{% endwith")
    print(f"  {{% with %}}   : {with_count}")
    print(f"  {{% endwith %}}: {endwith_count}")
    if with_count == 0:
        print("  ✅ Hakuna {% with %} – salama")
    elif with_count == endwith_count:
        print("  ✅ Zote zimefungwa")
    else:
        print(f"  ❌ KOSA: {with_count - endwith_count} isiyofungwa!")