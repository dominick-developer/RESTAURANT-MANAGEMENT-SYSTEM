from pathlib import Path
import re

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# ─── 1. Ongeza GPS fields kwenye Restaurant ───
if "latitude = models.DecimalField" in c:
    print("[SKIP] Restaurant GPS tayari ipo")
else:
    old = '''    status = models.CharField(max_length=20, default="ACTIVE")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name'''
    new = '''    status = models.CharField(max_length=20, default="ACTIVE")
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, help_text="GPS lat")
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, help_text="GPS lng")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name'''
    if old in c:
        c = c.replace(old, new, 1)
        print("[OK] Restaurant.latitude/longitude added")
    else:
        print("[WARN] Restaurant block not matched")

# ─── 2. Ongeza delivery fields kwenye RestaurantSettings ───
if "delivery_radius_km" in c:
    print("[SKIP] Delivery fields tayari zipo")
else:
    old_settings = '''    loyalty_min_points_for_reward = models.PositiveIntegerField(default=100, help_text="Points zinazohitajika kwa reward moja")'''
    new_settings = '''    loyalty_min_points_for_reward = models.PositiveIntegerField(default=100, help_text="Points zinazohitajika kwa reward moja")
    
    # Delivery / Geofencing
    delivery_enabled = models.BooleanField(default=False, help_text="Washa huduma ya delivery")
    delivery_radius_km = models.DecimalField(max_digits=5, decimal_places=2, default=5, help_text="Umbali wa juu wa delivery (km)")
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Ada ya delivery (TZS)")
    free_delivery_min_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Kiasi cha chini kwa delivery bure (0 = hakuna)")'''
    if old_settings in c:
        c = c.replace(old_settings, new_settings, 1)
        print("[OK] Delivery fields added to RestaurantSettings")
    else:
        print("[WARN] RestaurantSettings block not matched")

p.write_text(c, encoding="utf-8")
print("[OK] models.py imehifadhiwa")
