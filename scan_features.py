import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from django.apps import apps
from core.models import *
import core.models as cm

print("=" * 70)
print("MUHTASARI WA FAILI NA FEATURES")
print("=" * 70)

# 1. Models zote
print("\n📦 MODELS ZOTE (core/models.py):")
core_app = apps.get_app_config("core")
for model in core_app.get_models():
    print(f"  - {model.__name__:30} ({model._meta.verbose_name_plural})")

# 2. Views zote
print("\n👁️  VIEWS ZOTE (core/views.py):")
import core.views as cv
views = [name for name in dir(cv) if not name.startswith("_") and callable(getattr(cv, name))]
for v in sorted(views):
    print(f"  - {v}")

# 3. Faili za views
print("\n📁 FAILI ZA VIEWS:")
import glob
for f in sorted(glob.glob("core/*views*.py")):
    print(f"  - {f}")

# 4. Faili za templates
print("\n📁 TEMPLATES:")
for f in sorted(glob.glob("templates/core/**/*.html", recursive=True)):
    print(f"  - {f}")

# 5. URLs zote
print("\n🔗 URLS ZOTE:")
from django.urls import get_resolver
resolver = get_resolver()
def show_patterns(patterns, prefix=""):
    for p in patterns:
        if hasattr(p, "url_patterns"):
            show_patterns(p.url_patterns, prefix + str(p.pattern))
        else:
            print(f"  - {prefix}{p.pattern}")

# Show core urls only
from core import urls as core_urls
for p in core_urls.urlpatterns:
    print(f"  - /{p.pattern}")