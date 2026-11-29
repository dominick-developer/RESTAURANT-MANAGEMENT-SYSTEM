"""Kagua kila url name inayotajwa kwenye _sidebar.html vs urls.py."""
import os, django, re
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.urls import reverse, NoReverseMatch
from pathlib import Path

sidebar = Path("templates/_sidebar.html").read_text(encoding="utf-8")
# Tafuta kila {% url 'name' %} au {% url "name" %}
names = re.findall(r"""\{%\s*url\s+['"]([^'"]+)['"]""", sidebar)
unique_names = sorted(set(names))

print("=" * 60)
print(f"URLs zinazotajwa kwenye _sidebar.html: {len(unique_names)}")
print("=" * 60)

missing = []
for name in unique_names:
    # Kama ina parameter, jaribu sample
    try:
        if name == "order_track":
            url = reverse(name, kwargs={"session_token": "00000000-0000-0000-0000-000000000000"})
        else:
            url = reverse(name)
        print(f"[OK]     {name} -> {url}")
    except NoReverseMatch as e:
        missing.append(name)
        print(f"[MISS]   {name} <- HAIpo kwenye urls.py!")
    except Exception as e:
        print(f"[ERR]    {name}: {e}")

print()
if missing:
    print(f"⚠️  {len(missing)} URLs hazipo: {missing}")
    print("\nSuluhisho: Badilisha majina kwenye _sidebar.html kwa yale yaliyopo urls.py")
else:
    print("✅ URLs zote zinapatikana!")
