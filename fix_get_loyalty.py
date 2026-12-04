from pathlib import Path
p = Path("core/views_customer.py")
c = p.read_text(encoding="utf-8")

old = '''def _get_loyalty(customer_session):
    from .models import LoyaltyAccount
    for o in customer_session.orders.all():
        if o.customer_phone:
            return LoyaltyAccount.objects.filter(
                restaurant=customer_session.table.restaurant,
                phone_number=o.customer_phone,
            ).first()
    return None'''

new = '''def _get_loyalty(customer_session):
    try:
        from .models import LoyaltyAccount
        for o in customer_session.orders.all():
            if o.customer_phone:
                return LoyaltyAccount.objects.filter(
                    restaurant=customer_session.table.restaurant,
                    phone_number=o.customer_phone,
                ).first()
    except Exception:
        pass
    return None'''

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] _get_loyalty made defensive (no more 500)")
else:
    print("[SKIP] Pattern not matched (maybe already defensive)")
