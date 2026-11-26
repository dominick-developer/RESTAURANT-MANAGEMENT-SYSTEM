import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from core.models import MenuItem

count = MenuItem.objects.exclude(image="").update(image="")
print(f"OK: {count} items zimewekwa image=''")