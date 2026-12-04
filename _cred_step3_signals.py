from pathlib import Path
p = Path("core/signals.py")
c = p.read_text(encoding="utf-8")

if "recompute_restaurant_credibility" in c:
    print("[SKIP] Credibility signals already exist")
    raise SystemExit(0)

signals = '''

# ═══════════════════════════════════════════════════════════════
# CREDIBILITY + STAFF PERFORMANCE SIGNALS
# ═══════════════════════════════════════════════════════════════
from django.db.models import Avg, Count
from django.utils import timezone
from datetime import timedelta
from .models import Rating, RestaurantCredibility, StaffPerformance


def _compute_badges(cred):
    """Dynamic badges kulingana na score."""
    badges = []
    if cred.total_reviews >= 5:
        if cred.overall_score >= 4.5:
            badges.append({"icon": "🏆", "label": "Top Rated"})
        if cred.avg_food_quality >= 4.5:
            badges.append({"icon": "🍽️", "label": "Best Food"})
        if cred.avg_cleanliness >= 4.5:
            badges.append({"icon": "✨", "label": "Cleanest"})
        if cred.avg_staff_service >= 4.5:
            badges.append({"icon": "🌟", "label": "Best Hospitality"})
    return badges


@receiver(post_save, sender=Rating)
def recompute_restaurant_credibility(sender, instance, created, **kwargs):
    """Recompute restaurant credibility kila rating mpya."""
    if not created:
        return

    restaurant = instance.restaurant
    stats = Rating.objects.filter(restaurant=restaurant).aggregate(
        total=Count("id"),
        avg_food=Avg("food_quality"),
        avg_clean=Avg("cleanliness"),
        avg_staff=Avg("staff_service"),
    )

    overall = 0
    if stats["total"]:
        overall = round((stats["avg_food"] + stats["avg_clean"] + stats["avg_staff"]) / 3, 2)

    cred, _ = RestaurantCredibility.objects.get_or_create(restaurant=restaurant)
    cred.total_reviews = stats["total"] or 0
    cred.avg_food_quality = stats["avg_food"] or 0
    cred.avg_cleanliness = stats["avg_clean"] or 0
    cred.avg_staff_service = stats["avg_staff"] or 0
    cred.overall_score = overall
    cred.badges = _compute_badges(cred)
    cred.save()

    # Recompute staff performance (monthly) kama employee yupo
    if instance.employee:
        recompute_staff_monthly(instance.employee, restaurant)


def recompute_staff_monthly(employee, restaurant):
    """Recompute monthly performance ya mfanyakazi."""
    today = timezone.now().date()
    month_start = today.replace(day=1)

    # Angalia kama mwezi unaisha lini (mwezi ujao - 1 siku)
    if today.month == 12:
        month_end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
    else:
        month_end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)

    stats = Rating.objects.filter(
        employee=employee,
        restaurant=restaurant,
        created_at__date__gte=month_start,
        created_at__date__lte=month_end,
    ).aggregate(
        total=Count("id"),
        avg_staff=Avg("staff_service"),
    )

    perf, _ = StaffPerformance.objects.get_or_create(
        employee=employee,
        restaurant=restaurant,
        period_type="MONTH",
        period_start=month_start,
        defaults={"period_end": month_end},
    )
    perf.total_ratings = stats["total"] or 0
    perf.avg_staff_service = round(stats["avg_staff"] or 0, 2)

    # Dynamic badge ya staff
    badges = []
    if perf.total_ratings >= 3 and perf.avg_staff_service >= 4.5:
        badges.append({"icon": "🌟", "label": "Mhudumu Bora"})
    perf.badges = badges
    perf.save()


@receiver(post_save, sender=Restaurant)
def ensure_credibility(sender, instance, created, **kwargs):
    """Kila restaurant mpya ipate credibility record."""
    if created:
        RestaurantCredibility.objects.get_or_create(restaurant=instance)
'''

c = c.rstrip() + signals
p.write_text(c, encoding="utf-8")
print("[OK] Credibility + staff performance signals added")
