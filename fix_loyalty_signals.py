"""Ongeza signal ya kutoa points pale order inakamilika."""
from pathlib import Path

p = Path("core/signals.py")
c = p.read_text(encoding="utf-8")

signal_code = """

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
"""

if "award_loyalty_points" not in c:
    c = c.rstrip() + signal_code
    p.write_text(c, encoding="utf-8")
    print("[OK] Signal ya Loyalty Points imeongezwa.")
else:
    print("[SKIP] Signal tayari ipo.")
