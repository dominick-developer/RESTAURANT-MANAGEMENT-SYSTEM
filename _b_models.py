from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")
p = Path("core/models.py")
b = p.with_suffix(f".bak_{ts}.py")
b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
print(f"[OK] Backup: {b.name}")

c = p.read_text(encoding="utf-8")

# ─── 1. Extend RestaurantSettings: points + reward value + bump default ───
if "points_per_queue_join" in c:
    print("[SKIP] RestaurantSettings extensions tayari zipo")
else:
    old = '''    delivery_enabled = models.BooleanField(default=False, help_text="Washa huduma ya delivery")'''
    new = '''    points_per_queue_join = models.PositiveIntegerField(default=100, help_text="Points kwa kujiunga foleni")
    points_per_delivery = models.PositiveIntegerField(default=150, help_text="Points kwa kuomba delivery")
    loyalty_reward_value_tzs = models.DecimalField(max_digits=10, decimal_places=2, default=5000, help_text="Thamani ya reward (TZS) kwa points zilizowekwa")
    delivery_enabled = models.BooleanField(default=False, help_text="Washa huduma ya delivery")'''
    if old in c:
        c = c.replace(old, new, 1)
        print("[OK] RestaurantSettings: points_per_queue_join, points_per_delivery, loyalty_reward_value_tzs zimeongezwa")
    else:
        print("[WARN] RestaurantSettings pattern haipo")

# ─── 2. Extend Order with delivery fields ───
if "delivery_lat" in c:
    print("[SKIP] Order delivery fields tayari zipo")
else:
    old = '''    notes = models.TextField(blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True, help_text="Muda wa kula/kuagiza (pre-order)")'''
    new = '''    notes = models.TextField(blank=True)
    delivery_address = models.TextField(blank=True)
    delivery_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    delivery_lng = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True, help_text="Muda wa kula/kuagiza (pre-order)")'''
    if old in c:
        c = c.replace(old, new, 1)
        print("[OK] Order: delivery_address, delivery_lat, delivery_lng zimeongezwa")
    else:
        print("[WARN] Order pattern haipo")

# ─── 3. Add new models at END of file ───
if "class ServiceArea(" in c:
    print("[SKIP] ServiceArea tayari ipo")
else:
    new_models = '''

# ═══════════════════════════════════════════════════════════════
# SERVICE AREAS / QUEUE / DELIVERY (Awamu B+)
# ═══════════════════════════════════════════════════════════════

class ServiceArea(models.Model):
    """Eneo maarufu la delivery (Mikocheni, Masaki, Kariakoo...)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    radius_km = models.DecimalField(max_digits=5, decimal_places=2, default=3)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class QueueTicket(models.Model):
    """Nafasi ya mteja kwenye foleni (dakika 15 hold)."""
    STATUS_CHOICES = [
        ("HOLDING", "Inashikilia"),
        ("CONVERTED", "Imegeuzwa oda"),
        ("EXPIRED", "Imeisha muda"),
        ("CANCELLED", "Imeachwa"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="queue_tickets")
    phone = models.CharField(max_length=20)
    customer_name = models.CharField(max_length=150, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="HOLDING")
    expires_at = models.DateTimeField()
    customer_session = models.CharField(max_length=64, blank=True, db_index=True)
    points_awarded = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def is_active(self):
        return self.status == "HOLDING" and self.expires_at > timezone.now()

    @property
    def seconds_remaining(self):
        delta = self.expires_at - timezone.now()
        return max(0, int(delta.total_seconds()))


class DeliveryRequest(models.Model):
    """Ombi la delivery — lina GPS na eneo maarufu."""
    STATUS_CHOICES = [
        ("PENDING", "Inasubiri"),
        ("ACCEPTED", "Imekubaliwa"),
        ("EXPIRED", "Imeisha muda"),
        ("CANCELLED", "Imeachwa"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="delivery_requests")
    phone = models.CharField(max_length=20)
    customer_name = models.CharField(max_length=150, blank=True)
    address_text = models.TextField()
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    service_area = models.ForeignKey(ServiceArea, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    expires_at = models.DateTimeField()
    customer_session = models.CharField(max_length=64, blank=True, db_index=True)
    points_awarded = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
'''
    c = c.rstrip() + new_models
    print("[OK] ServiceArea, QueueTicket, DeliveryRequest zimeongezwa")

p.write_text(c, encoding="utf-8")
print("[OK] models.py imehifadhiwa")
