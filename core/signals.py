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
