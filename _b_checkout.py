from pathlib import Path

p = Path("core/views_customer_app.py")
c = p.read_text(encoding="utf-8")

# Find the checkout function and add reward redemption
# Look for: "total = subtotal + tax"
old = '''        settings_obj = getattr(restaurant, "settings", None)
        tax = (subtotal * (settings_obj.tax_pct if settings_obj else 0) / 100) if settings_obj else Decimal("0")
        total = subtotal + tax'''

if old not in c:
    print("[WARN] checkout pattern haipo — angalia manually")
    raise SystemExit(0)

if "use_points" in c:
    print("[SKIP] checkout redemption tayari ipo")
    raise SystemExit(0)

new = '''        settings_obj = getattr(restaurant, "settings", None)
        tax = (subtotal * (settings_obj.tax_pct if settings_obj else 0) / 100) if settings_obj else Decimal("0")
        total = subtotal + tax

        # ─── Points redemption ───
        use_points = request.POST.get("use_points") == "on"
        reward_discount = Decimal("0")
        points_used = 0
        if use_points and pref.phone and settings_obj:
            from .models import LoyaltyAccount, LoyaltyTransaction
            min_pts = settings_obj.loyalty_min_points_for_reward or 1000
            reward_val = settings_obj.loyalty_reward_value_tzs or Decimal("5000")
            acc = LoyaltyAccount.objects.filter(
                restaurant=restaurant, phone_number=pref.phone
            ).first()
            if acc and acc.points_balance >= min_pts:
                acc.points_balance -= min_pts
                acc.save(update_fields=["points_balance"])
                LoyaltyTransaction.objects.create(
                    account=acc, points=-min_pts,
                    transaction_type="REDEEM",
                    description=f"Punguzo TZS {reward_val}",
                )
                reward_discount = min(reward_val, total)
                points_used = min_pts
                total = max(Decimal("0"), total - reward_discount)'''

c = c.replace(old, new, 1)

# Also need to save points_used on order — add to Order.create fields
old_create = '''        order = Order.objects.create(
            order_number=Order.next_order_number(restaurant),
            restaurant=restaurant,
            type=order_type,
            status="SUBMITTED",
            payment_status="PENDING",
            subtotal=subtotal,
            tax_amount=tax,
            service_charge=Decimal("0"),
            total_amount=total,
            customer_name=pref.full_name,
            customer_phone=pref.phone,
            scheduled_for=scheduled_for,
            notes=request.POST.get("notes", ""),
        )'''

new_create = '''        order = Order.objects.create(
            order_number=Order.next_order_number(restaurant),
            restaurant=restaurant,
            type=order_type,
            status="SUBMITTED",
            payment_status="PENDING",
            subtotal=subtotal,
            tax_amount=tax,
            service_charge=Decimal("0"),
            discount_amount=reward_discount,
            total_amount=total,
            customer_name=pref.full_name,
            customer_phone=pref.phone,
            scheduled_for=scheduled_for,
            notes=request.POST.get("notes", ""),
        )'''

if old_create in c:
    c = c.replace(old_create, new_create, 1)
    print("[OK] Order.create: discount_amount imeongezwa")

p.write_text(c, encoding="utf-8")
print("[OK] Checkout: points redemption imeongezwa")
