import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()

from core.models import MenuItem

items = MenuItem.objects.all().order_by("category__sort_order", "name_en")
with_img = items.exclude(image="").count()
without = items.filter(image="").count()

print("=" * 70)
print(f"JUMLA: {items.count()} items | Zina picha: {with_img} | Hazina: {without}")
print("=" * 70)
for item in items:
    status = "[OK]  " if item.image else "[MISS]"
    print(f"{status} {item.name_en}")

if without > 0:
    print(f"\nItems {without} zina kosa picha – unaweza kuzipakia manually kupitia /admin/")