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
