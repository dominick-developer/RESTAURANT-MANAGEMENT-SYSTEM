from pathlib import Path
p = Path("core/views_customer.py")
c = p.read_text(encoding="utf-8")

if "_get_loyalty" in c:
    print("[SKIP] Loyalty helper already exists")
    raise SystemExit(0)

if "def order_track(" not in c:
    print("[WARN] order_track function NOT found")
    raise SystemExit(1)

helper = '''

def _get_loyalty(customer_session):
    from .models import LoyaltyAccount
    for o in customer_session.orders.all():
        if o.customer_phone:
            return LoyaltyAccount.objects.filter(
                restaurant=customer_session.table.restaurant,
                phone_number=o.customer_phone,
            ).first()
    return None

'''

c = c.replace("def order_track(", helper + "def order_track(", 1)

old_ctx = '''        "orders": orders,
        "total_spent": total_spent,
    })'''

new_ctx = '''        "orders": orders,
        "total_spent": total_spent,
        "loyalty": _get_loyalty(customer_session),
    })'''

if old_ctx in c:
    c = c.replace(old_ctx, new_ctx, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] order_track updated with loyalty")
else:
    print("[WARN] Context block not matched")
    print("Current order_track function:")
    idx = c.find("def order_track(")
    print(c[idx:idx+700])
