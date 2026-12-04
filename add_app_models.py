from pathlib import Path
import re

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# ─── 1. Ongeza scheduled_for kwenye Order ───
if "scheduled_for = models.DateTimeField" not in c:
    # Ongeza baada ya notes field kwenye Order
    old = '''    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["restaurant", "status", "created_at"]),
            models.Index(fields=["session"]),
        ]'''
    new = '''    notes = models.TextField(blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True, help_text="Muda wa kula/kuagiza (pre-order)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["restaurant", "status", "created_at"]),
            models.Index(fields=["session"]),
            models.Index(fields=["scheduled_for"]),
        ]'''
    if old in c:
        c = c.replace(old, new, 1)
        print("[OK] Order.scheduled_for imeongezwa")
    else:
        print("[WARN] Order block not matched")
else:
    print("[SKIP] Order.scheduled_for tayari ipo")

# ─── 2. Ongeza CustomerPreference model ───
if "class CustomerPreference" in c:
    print("[SKIP] CustomerPreference tayari ipo")
else:
    model = '''

# ═══════════════════════════════════════════════════════════════
# CUSTOMER PREFERENCE (Bila auth — session-based)
# ═══════════════════════════════════════════════════════════════

class CustomerPreference(models.Model):
    """Inahifadhi maswai ya mteja kwa session ya browser (bila akaunti)."""
    MEAL_CHOICES = [
        ("BREAKFAST", "Breakfast"),
        ("LUNCH", "Lunch"),
        ("DINNER", "Dinner"),
    ]

    session_key = models.CharField(max_length=64, unique=True, db_index=True)
    device_id = models.CharField(max_length=64, blank=True, db_index=True)
    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    preferred_meal_type = models.CharField(max_length=20, choices=MEAL_CHOICES, default="LUNCH")
    preferred_eat_time = models.TimeField(null=True, blank=True)
    language = models.CharField(
        max_length=5, default="sw",
        choices=[("sw", "Kiswahili"), ("en", "English")],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.full_name or 'Mgeni'} ({self.phone or 'no phone'})"
'''
    c = c.rstrip() + model
    p.write_text(c, encoding="utf-8")
    print("[OK] CustomerPreference model imeongezwa")
