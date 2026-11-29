from pathlib import Path
p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

if "class LoyaltyAccount" in c:
    print("[SKIP] Models already exist")
    raise SystemExit(0)

models = '''

# ═══════════════════════════════════════════════════════════════
# LOYALTY & PWA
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
    points = models.IntegerField()
    transaction_type = models.CharField(max_length=15, choices=TYPES)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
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
'''

c = c.rstrip() + models
p.write_text(c, encoding="utf-8")
print("[OK] Models zimeongezwa kwenye models.py")
