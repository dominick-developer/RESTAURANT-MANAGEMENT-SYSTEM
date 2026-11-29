"""Rekebisha order_checkout view kushughulikia Pay Now na Pay Later."""
from pathlib import Path
import re

p = Path("core/views_customer.py")
c = p.read_text(encoding="utf-8")

# 1. Tafuta mahali Order inaundwa na ongeza logic ya malipo
old_order_create = """        order = Order.objects.create(
            order_number=Order.next_order_number(restaurant),
            restaurant=restaurant, table=table, session=session,
            type="DINE_IN", status="SUBMITTED", payment_status="PENDING",
            subtotal=subtotal, tax_amount=tax, service_charge=service, total_amount=total,
            customer_name=request.POST.get("customer_name", ""),
            customer_phone=request.POST.get("customer_phone", ""),
        )"""

new_order_create = """        # Chukua chaguo la malipo kutoka kwa fomu
        payment_option = request.POST.get("payment_option", "PAY_LATER")
        initial_payment_status = "PAID" if payment_option == "PAY_NOW" else "PENDING"

        order = Order.objects.create(
            order_number=Order.next_order_number(restaurant),
            restaurant=restaurant, table=table, session=session,
            type="DINE_IN", status="SUBMITTED", payment_status=initial_payment_status,
            subtotal=subtotal, tax_amount=tax, service_charge=service, total_amount=total,
            customer_name=request.POST.get("customer_name", ""),
            customer_phone=request.POST.get("customer_phone", ""),
        )

        # Kama ni Pay Now, tengeneza risiti ya malipo (Mock payment for now)
        if payment_option == "PAY_NOW":
            Payment.objects.create(
                order=order, restaurant=restaurant, method="CASH",
                amount=total, status="PAID",
                confirmed_by="Customer (Pay Now)", confirmed_at=timezone.now()
            )"""

if "payment_option = request.POST.get" not in c:
    c = c.replace(old_order_create, new_order_create, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] views_customer.py imesasishwa kushughulikia Pay Now/Later.")
else:
    print("[SKIP] views_customer.py tayari ina mabadiliko haya.")
