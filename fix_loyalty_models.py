"""Ongeza models za Loyalty, PWA na Promo Settings."""
from pathlib import Path

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# 1. Ongeza fields kwenye RestaurantSettings
old_settings = """    require_payment_first = models.BooleanField(default=False)
    allow_guest_checkout = models.BooleanField(default=True)"""

new_settings = """    require_payment_first = models.BooleanField(default=False)
    allow_guest_checkout = models.BooleanField(default=True)
    
    # Promo & Loyalty Settings
    promo_banner_enabled = models.BooleanField(default=True, help_text="Washa/Kuzima promo banner ya app")
    promo_heading = models.CharField(max_length=100, default="MORE ORDERS. MORE REWARDS!", blank=True)
    promo_message = models.TextField(default="Install our app today and enjoy exclusive rewards every time you visit us.", blank=True)
    loyalty_points_per_1000 = models.PositiveIntegerField(default=10, help_text="Points kwa kila TZS 1000 iliyotumika")
    loyalty_min_points_for_reward = models.PositiveIntegerField(default=100, help_text="Points zinazohitajika kwa reward moja")"""

c = c.replace(old_settings, new_settings, 1)

# 2. Ongeza Models mpya mwishoni mwa faili
new_models = """

# ═══════════════════════════════════════════════════════════════
# LOYALTY & PWA (Customer App Features)
# ═══════════════════════════════════════════════════════════════

class LoyaltyAccount(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="loyalty_accounts")
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE, null=True, blank=True, related_name="loyalty_account")
    phone_number = models.CharField(max_length=20, db_index=True)
    points_balance = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("restaurant", "phone_number")]
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.phone_number} ({self.points_balance} pts)"


class LoyaltyTransaction(models.Model):
    TYPES = [("EARNED", "Earned"), ("REDEEMED", "Redeemed"), ("ADJUSTED", "Adjusted")]
    
    account = models.ForeignKey(LoyaltyAccount, on_delete=models.CASCADE, related_name="transactions")
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True)
    points = models.IntegerField()  # Positive for earned, negative for redeemed
    transaction_type = models.CharField(max_length=15, choices=TYPES)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        # Kinga: Kuzuia points kuongezwa mara mbili kwa order moja
        unique_together = [("account", "order", "transaction_type")]

    def __str__(self):
        return f"{self.account.phone_number}: {self.transaction_type} {self.points}"


class PWASubscription(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=20, db_index=True, blank=True)
    endpoint = models.URLField(max_length=500)
    p256dh = models.CharField(max_length=255)
    auth = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("restaurant", "endpoint")]
"""

if "class LoyaltyAccount" not in c:
    c = c.rstrip() + new_models
    p.write_text(c, encoding="utf-8")
    print("[OK] Models za Loyalty na PWA zimeongezwa.")
else:
    print("[SKIP] Models tayari zipo.")
