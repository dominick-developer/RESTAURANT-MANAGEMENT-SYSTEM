from pathlib import Path

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

if "class MatchEvent(" in c:
    print("[SKIP] Match Day models already exist")
    raise SystemExit(0)

models = '''

# ═══════════════════════════════════════════════════════════════
# MATCH DAY MODE (AFCON / Sports Viewing)
# ═══════════════════════════════════════════════════════════════

class MatchEvent(models.Model):
    """Mechi ya mpira ambayo mgahawa unaonyesha."""
    SPORTS = [
        ("FOOTBALL", "Football"),
        ("BASKETBALL", "Basketball"),
        ("OTHER", "Other"),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="match_events")
    title = models.CharField(max_length=150, help_text="Mfano: Tanzania vs Kenya — AFCON 2026")
    sport = models.CharField(max_length=20, choices=SPORTS, default="FOOTBALL")
    league = models.CharField(max_length=80, blank=True, help_text="Mfano: AFCON, Premier League")
    team_home = models.CharField(max_length=80)
    team_away = models.CharField(max_length=80)
    team_home_logo = models.ImageField(upload_to="matches/teams/", blank=True, null=True)
    team_away_logo = models.ImageField(upload_to="matches/teams/", blank=True, null=True)
    match_datetime = models.DateTimeField(help_text="Muda mechi inaanza")
    kickoff_end = models.DateTimeField(null=True, blank=True, help_text="Muda mechi inaisha (approx)")
    banner = models.ImageField(upload_to="matches/banners/", blank=True, null=True)
    
    # Special menu ya siku ya mechi
    special_menu_enabled = models.BooleanField(default=False)
    
    # Half-time promotion
    halftime_promo_title = models.CharField(max_length=150, blank=True)
    halftime_promo_message = models.TextField(blank=True)
    halftime_promo_discount_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Status
    is_published = models.BooleanField(default=True, help_text="Onyesha kwenye app")
    is_featured = models.BooleanField(default=False, help_text="Pinned juu")
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["match_datetime"]
        indexes = [
            models.Index(fields=["restaurant", "match_datetime"]),
            models.Index(fields=["is_published", "match_datetime"]),
        ]

    def __str__(self):
        return f"{self.team_home} vs {self.team_away} — {self.match_datetime.strftime('%d %b %Y %H:%M')}"

    @property
    def is_live(self):
        from django.utils import timezone
        now = timezone.now()
        if self.kickoff_end:
            return self.match_datetime <= now <= self.kickoff_end
        return self.match_datetime <= now and now <= (self.match_datetime + timezone.timedelta(hours=2))

    @property
    def is_upcoming(self):
        from django.utils import timezone
        return self.match_datetime > timezone.now()

    @property
    def status_badge(self):
        if self.is_live:
            return "LIVE"
        elif self.is_upcoming:
            return "UPCOMING"
        return "ENDED"


class TableReservation(models.Model):
    """Reservation ya meza kwa mechi."""
    STATUS = [
        ("PENDING", "Pending"),
        ("CONFIRMED", "Confirmed"),
        ("CANCELLED", "Cancelled"),
        ("COMPLETED", "Completed"),
        ("NO_SHOW", "No Show"),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name="reservations")
    match_event = models.ForeignKey(MatchEvent, on_delete=models.CASCADE, related_name="reservations")
    table = models.ForeignKey(RestaurantTable, on_delete=models.CASCADE, related_name="reservations")
    
    customer_name = models.CharField(max_length=150)
    customer_phone = models.CharField(max_length=20, db_index=True)
    customer_email = models.EmailField(blank=True)
    party_size = models.PositiveIntegerField(default=2, help_text="Idadi ya watu")
    
    reservation_date = models.DateField()
    reservation_time = models.TimeField()
    notes = models.TextField(blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS, default="PENDING")
    confirmed_by = models.CharField(max_length=150, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_reason = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["restaurant", "status", "reservation_date"]),
            models.Index(fields=["match_event", "status"]),
        ]
        unique_together = [
            ("match_event", "table", "reservation_date", "reservation_time"),
        ]

    def __str__(self):
        return f"{self.customer_name} — {self.table.label} ({self.match_event.title})"


class MatchDayMenu(models.Model):
    """Menu maalum ya siku ya mechi (finger foods, drinks, combos)."""
    match_event = models.ForeignKey(MatchEvent, on_delete=models.CASCADE, related_name="special_menu_items")
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="matches/menu/", blank=True, null=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.CharField(max_length=80, default="Finger Foods")
    serves = models.PositiveIntegerField(default=1, help_text="Inatosha watu wangapi")
    is_combo = models.BooleanField(default=False)
    available = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.name} (TZS {self.price})"
'''

c = c.rstrip() + models
p.write_text(c, encoding="utf-8")
print("[OK] MatchEvent + TableReservation + MatchDayMenu models added")
