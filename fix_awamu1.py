"""Awamu 1 - production blockers. Idempotent (unaweza kuirudia)."""
from pathlib import Path

BASE = Path.cwd()
stats = {"OK": 0, "SKIP": 0, "WARN": 0, "ERR": 0}

def log(tag, msg):
    stats[tag] = stats.get(tag, 0) + 1
    print(f"[{tag:4s}] {msg}")

def read(p):
    return p.read_text(encoding="utf-8")

def write(p, c):
    p.write_text(c, encoding="utf-8")

# ============ Fix 1: settings.py STORAGES ============
try:
    p = BASE / "config" / "settings.py"
    c = read(p)
    old = 'STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"'
    new = (
        'STORAGES = {\n'
        '    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},\n'
        '    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},\n'
        '}'
    )
    if "STORAGES = {" in c:
        log("SKIP", "Fix 1: STORAGES already present")
    elif old in c:
        write(p, c.replace(old, new, 1))
        log("OK", "Fix 1: STORAGES (settings.py)")
    else:
        log("WARN", "Fix 1: pattern not found in settings.py")
except Exception as e:
    log("ERR", f"Fix 1: {e}")

# ============ Fix 2: models.py timezone import ============
try:
    p = BASE / "core" / "models.py"
    c = read(p)
    if "from django.utils import timezone" in c:
        log("SKIP", "Fix 2: timezone imported")
    else:
        anchor = "from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager"
        if anchor in c:
            write(p, c.replace(anchor, anchor + "\nfrom django.utils import timezone", 1))
            log("OK", "Fix 2: timezone import (models.py)")
        else:
            log("WARN", "Fix 2: anchor not found")
except Exception as e:
    log("ERR", f"Fix 2: {e}")

# ============ Fix 3a: Order.next_order_number ============
try:
    p = BASE / "core" / "models.py"
    c = read(p)
    old = (
        '    @staticmethod\n'
        '    def next_order_number(restaurant):\n'
        '        from django.utils import timezone\n'
        '        year = timezone.now().year\n'
        '        last = Order.objects.filter(restaurant=restaurant, order_number__startswith=f"ORD-{year}-").count()\n'
        '        return f"ORD-{year}-{str(last + 1).zfill(6)}"'
    )
    new = (
        '    @staticmethod\n'
        '    def next_order_number(restaurant):\n'
        '        from django.db import transaction\n'
        '        from django.db.models import Max\n'
        '        year = timezone.now().year\n'
        '        prefix = f"ORD-{year}-"\n'
        '        with transaction.atomic():\n'
        '            Restaurant.objects.select_for_update().get(pk=restaurant.pk)\n'
        '            last = Order.objects.filter(\n'
        '                restaurant=restaurant, order_number__startswith=prefix\n'
        '            ).aggregate(m=Max("order_number"))["m"]\n'
        '        n = int(last.split("-")[-1]) + 1 if last else 1\n'
        '        return f"{prefix}{str(n).zfill(6)}"'
    )
    if old in c:
        write(p, c.replace(old, new, 1))
        log("OK", "Fix 3a: Order.next_order_number")
    elif "select_for_update" in c and "next_order_number" in c:
        log("SKIP", "Fix 3a: already applied")
    else:
        log("WARN", "Fix 3a: pattern not found")
except Exception as e:
    log("ERR", f"Fix 3a: {e}")

# ============ Fix 3b: PurchaseOrder.next_number ============
try:
    p = BASE / "core" / "models.py"
    c = read(p)
    old = (
        '    @staticmethod\n'
        '    def next_number(restaurant):\n'
        '        from django.utils import timezone\n'
        '        year = timezone.now().year\n'
        '        last = PurchaseOrder.objects.filter(restaurant=restaurant, po_number__startswith=f"PO-{year}-").count()\n'
        '        return f"PO-{year}-{str(last + 1).zfill(5)}"'
    )
    new = (
        '    @staticmethod\n'
        '    def next_number(restaurant):\n'
        '        from django.db import transaction\n'
        '        from django.db.models import Max\n'
        '        year = timezone.now().year\n'
        '        prefix = f"PO-{year}-"\n'
        '        with transaction.atomic():\n'
        '            Restaurant.objects.select_for_update().get(pk=restaurant.pk)\n'
        '            last = PurchaseOrder.objects.filter(\n'
        '                restaurant=restaurant, po_number__startswith=prefix\n'
        '            ).aggregate(m=Max("po_number"))["m"]\n'
        '        n = int(last.split("-")[-1]) + 1 if last else 1\n'
        '        return f"{prefix}{str(n).zfill(5)}"'
    )
    if old in c:
        write(p, c.replace(old, new, 1))
        log("OK", "Fix 3b: PurchaseOrder.next_number")
    elif "def next_number" in c and "select_for_update" in c:
        log("SKIP", "Fix 3b: already applied")
    else:
        log("WARN", "Fix 3b: pattern not found")
except Exception as e:
    log("ERR", f"Fix 3b: {e}")

# ============ Fix 4a: signals.py ============
try:
    p = BASE / "core" / "signals.py"
    c = read(p)
    if "ensure_restaurant_settings" in c:
        log("SKIP", "Fix 4a: signal already present")
    else:
        c = c.rstrip() + (
            "\n\n\n"
            "from django.db.models.signals import post_save\n"
            "from django.dispatch import receiver\n"
            "from .models import Restaurant, RestaurantSettings\n"
            "\n\n"
            "@receiver(post_save, sender=Restaurant)\n"
            "def ensure_restaurant_settings(sender, instance, created, **kwargs):\n"
            "    if created:\n"
            "        RestaurantSettings.objects.get_or_create(restaurant=instance)\n"
        )
        write(p, c)
        log("OK", "Fix 4a: signal (signals.py)")
except Exception as e:
    log("ERR", f"Fix 4a: {e}")

# ============ Fix 4b: apps.py ready() ============
try:
    p = BASE / "core" / "apps.py"
    c = read(p)
    if "def ready(self)" in c:
        log("SKIP", "Fix 4b: ready() already present")
    elif "class CoreConfig" in c:
        c = c.rstrip() + (
            "\n\n"
            "    def ready(self):\n"
            "        from . import signals  # noqa: F401\n"
        )
        write(p, c)
        log("OK", "Fix 4b: ready() (apps.py)")
    else:
        log("WARN", "Fix 4b: CoreConfig class not found")
except Exception as e:
    log("ERR", f"Fix 4b: {e}")

# ============ Fix 5: order_checkout (views.py) ============
try:
    p = BASE / "core" / "views.py"
    c = read(p)
    old = (
        '    with transaction.atomic():\n'
        '        subtotal = Decimal("0")\n'
        '        lines = []\n'
        '        for line in cart.values():\n'
        '            item = MenuItem.objects.get(id=line["item_id"], restaurant=restaurant, availability="AVAILABLE", active=True)\n'
        '            variant = MenuItemVariant.objects.get(id=line["variant_id"]) if line["variant_id"] else None\n'
        '            unit_price = item.price + (variant.price_delta if variant else Decimal("0"))\n'
        '            line_total = unit_price * line["quantity"]\n'
        '            subtotal += line_total\n'
        '            lines.append({\n'
        '                "item": item, "variant": variant, "name": line["name"],\n'
        '                "unit_price": unit_price, "quantity": line["quantity"],\n'
        '                "line_total": line_total, "notes": line["notes"],\n'
        '            })'
    )
    new = (
        '    with transaction.atomic():\n'
        '        subtotal = Decimal("0")\n'
        '        lines = []\n'
        '        removed = []\n'
        '        for line in cart.values():\n'
        '            item = MenuItem.objects.filter(\n'
        '                id=line["item_id"], restaurant=restaurant,\n'
        '                availability="AVAILABLE", active=True,\n'
        '            ).first()\n'
        '            if not item:\n'
        '                removed.append(line["name"])\n'
        '                continue\n'
        '\n'
        '            variant = None\n'
        '            if line["variant_id"]:\n'
        '                variant = MenuItemVariant.objects.filter(\n'
        '                    id=line["variant_id"], item=item, active=True,\n'
        '                ).first()\n'
        '\n'
        '            unit_price = item.price + (variant.price_delta if variant else Decimal("0"))\n'
        '            line_total = unit_price * line["quantity"]\n'
        '            subtotal += line_total\n'
        '            lines.append({\n'
        '                "item": item, "variant": variant, "name": line["name"],\n'
        '                "unit_price": unit_price, "quantity": line["quantity"],\n'
        '                "line_total": line_total, "notes": line["notes"],\n'
        '            })\n'
        '\n'
        '        if not lines:\n'
        '            messages.error(request, "Bidhaa zote kwenye cart hazipatikani sasa. Tafadhali ongeza tena.")\n'
        '            return redirect("order_menu", token=token)\n'
        '\n'
        '        if removed:\n'
        '            messages.warning(request, "Bidhaa hizi hazipatikani na zimeondolewa: " + ", ".join(removed))'
    )
    if old in c:
        write(p, c.replace(old, new, 1))
        log("OK", "Fix 5: order_checkout (views.py)")
    elif "removed = []" in c and "hazipatikani" in c:
        log("SKIP", "Fix 5: already applied")
    else:
        log("WARN", "Fix 5: checkout pattern not found")
except Exception as e:
    log("ERR", f"Fix 5: {e}")

print()
print("Results: " + ", ".join(f"{k}={v}" for k, v in stats.items()))
if stats["ERR"]:
    print("Kuna errors - angalia juu")
elif stats["WARN"]:
    print("Kuna patterns zisizopatikana - tuma sehemu husika nikurekebishie")
else:
    print("Zote zimefanyika. Endelea na Hatua 3.")
