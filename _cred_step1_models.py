from pathlib import Path

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

if "class Rating(" in c:
    print("[SKIP] Rating models already exist")
    raise SystemExit(0)

models = '''

# ═══════════════════════════════════════════════════════════════
# VERIFIED CREDIBILITY & STAFF REWARDS
# ═══════════════════════════════════════════════════════════════

class Rating(models.Model):
    """Verified customer rating (only after COMPLETED order)."""
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="rating")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="ratings")
    customer_phone = models.CharField(max_length=20, blank=True, db_index=True)
    employee = models.ForeignKey("Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="ratings_received")

    food_quality = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    cleanliness = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    staff_service = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True, max_length=500)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["restaurant", "-created_at"]),
            models.Index(fields=["employee", "-created_at"]),
        ]

    @property
    def avg_score(self):
        return round((self.food_quality + self.cleanliness + self.staff_service) / 3, 2)

    def __str__(self):
        return f"Rating for {self.order.order_number}: {self.avg_score}/5"


class RestaurantCredibility(models.Model):
    """Aggregated credibility per restaurant."""
    restaurant = models.OneToOneField(Restaurant, on_delete=models.CASCADE, related_name="credibility")
    total_reviews = models.PositiveIntegerField(default=0)
    avg_food_quality = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    avg_cleanliness = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    avg_staff_service = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    overall_score = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    badges = models.JSONField(default=list, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.restaurant.name}: {self.overall_score}/5 ({self.total_reviews} reviews)"


class StaffPerformance(models.Model):
    """Periodic staff performance (weekly/monthly/quarterly)."""
    PERIOD_TYPES = [("WEEK", "Wiki"), ("MONTH", "Mwezi"), ("QUARTER", "Robo Mwaka")]

    employee = models.ForeignKey("Employee", on_delete=models.CASCADE, related_name="performance_records")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="staff_performances")
    period_type = models.CharField(max_length=20, choices=PERIOD_TYPES)
    period_start = models.DateField()
    period_end = models.DateField()

    total_ratings = models.PositiveIntegerField(default=0)
    avg_staff_service = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    badges = models.JSONField(default=list, blank=True)
    reward_issued = models.CharField(max_length=200, blank=True, help_text="Mfano: TZS 50,000 bonus")
    reward_issued_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-period_start", "-avg_staff_service"]
        unique_together = [("employee", "period_type", "period_start")]

    def __str__(self):
        return f"{self.employee.user.full_name} ({self.period_type}): {self.avg_staff_service}/5"
'''

c = c.rstrip() + models
p.write_text(c, encoding="utf-8")
print("[OK] Rating + RestaurantCredibility + StaffPerformance models added")
