import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.template.loader import get_template
from django.template import TemplateSyntaxError
from pathlib import Path

print("Inakagua templates...")
for p in Path("templates").rglob("*.html"):
    rel = p.relative_to("templates")
    try:
        get_template(str(rel))
    except TemplateSyntaxError as e:
        print(f"[KOSA] {rel}: {e}")
    except Exception as e:
        print(f"[TAHADHARI] {rel}: {e}")
print("Ukaguzi umekamilika. Kama hakuna [KOSA], templates ziko sawa.")
