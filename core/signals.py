from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.db import transaction
from django.utils import timezone
from .models import (
    Order, OrderStatusHistory, Notification, Customer,
    InventoryTransaction, InventoryItem,
)


@receiver(post_save, sender=Order)
def order_created(sender, instance, created, **kwargs):
    if not created or instance.status != "SUBMITTED":
        return

    table_label = instance.table.label if instance.table else "Takeaway"

    Notification.objects.create(
        restaurant=instance.restaurant, role="WAITER",
        title=f"Oda mpya: {instance.order_number}",
        message=f"{table_label} – TZS {instance.total_amount}",
        link="/waiter/",
    )
    Notification.objects.create(
        restaurant=instance.restaurant, role="CHEF",
        title=f"Oda mpya jikoni: {instance.order_number}",
        message=table_label,
        link="/kds/",
    )

    # ── Unda au sasisha customer ikiwa na simu ──
    if instance.customer_phone:
        customer, _ = Customer.objects.get_or_create(
            restaurant=instance.restaurant,
            phone=instance.customer_phone,
            defaults={"name": instance.customer_name or ""},
        )
        customer.total_spent = (customer.total_spent or 0) + instance.total_amount
        customer.last_order_at = timezone.now()
        customer.loyalty_points = int((customer.total_spent or 0) // 10000)
        if instance.customer_name and not customer.name:
            customer.name = instance.customer_name
        customer.save()


def _deduct_recipe_inventory(order, user_label="System"):
    """Deduct ingredients kwa kila OrderItem kwa kutumia recipe – ONCE only."""
    # Check kama tayari tumeshafanya deduction kwa order hii
    if InventoryTransaction.objects.filter(order=order, type="USAGE").exists():
        return

    with transaction.atomic():
        for order_item in order.items.select_related("item"):
            try:
                recipe = order_item.item.recipe
            except Exception:
                continue

            for ing in recipe.ingredients.select_related("inventory_item"):
                qty = ing.quantity * order_item.quantity
                InventoryTransaction.objects.create(
                    restaurant=order.restaurant,
                    item=ing.inventory_item,
                    type="USAGE",
                    quantity=-qty,
                    order=order,
                    notes=f"Matumizi ya oda {order.order_number}",
                    created_by=user_label,
                )
                InventoryItem.objects.filter(pk=ing.inventory_item.pk).update(
                    current_stock=models_stock_sub(ing.inventory_item.current_stock, qty)
                )


def models_stock_sub(current, qty):
    from decimal import Decimal
    return (current or Decimal("0")) - (qty or Decimal("0"))


from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Restaurant, RestaurantSettings


@receiver(post_save, sender=Restaurant)
def ensure_restaurant_settings(sender, instance, created, **kwargs):
    if created:
        RestaurantSettings.objects.get_or_create(restaurant=instance)

# ═══════════════════════════════════════════════════════════════
# LOYALTY POINTS SIGNAL
# ═══════════════════════════════════════════════════════════════
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order, LoyaltyAccount, LoyaltyTransaction, RestaurantSettings

@receiver(post_save, sender=Order)
def award_loyalty_points(sender, instance, created, **kwargs):
    # Tupe points kama order imelipwa na imekamilika
    if instance.status == "COMPLETED" and instance.payment_status == "PAID":
        
        # Chukua namba ya simu (kutoka Order au Customer)
        phone = instance.customer_phone
        if not phone:
            return # Hana namba, hatuwezi kumpa points
            
        try:
            r_settings = instance.restaurant.settings
            points_rate = r_settings.loyalty_points_per_1000
        except Exception:
            points_rate = 10 # Default
            
        # Hesabu points (mfano: kila TZS 1000 inatoa points 10)
        amount = float(instance.total_amount)
        points_to_award = int((amount / 1000) * points_rate)
        
        if points_to_award > 0:
            # Tafuta au unda akaunti ya loyalty
            account, _ = LoyaltyAccount.objects.get_or_create(
                restaurant=instance.restaurant,
                phone_number=phone
            )
            
            # Kinga: get_or_create inazuia points kuongezwa mara mbili kwa order hii
            tx, created_tx = LoyaltyTransaction.objects.get_or_create(
                account=account,
                order=instance,
                transaction_type="EARNED",
                defaults={
                    "points": points_to_award,
                    "description": f"Points from Order {instance.order_number}"
                }
            )
            
            # Kama ni mara ya kwanza, ongeza kwenye balance
            if created_tx:
                account.points_balance += points_to_award
                account.save()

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
