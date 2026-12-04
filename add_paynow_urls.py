from pathlib import Path
p = Path("core/urls.py")
c = p.read_text(encoding="utf-8")

if "pay_now" not in c:
    # Ongeza karibu na order_confirmation
    old = '    path("order/confirmation/<uuid:order_id>/", views_customer.order_confirmation, name="order_confirmation"),'
    new = old + '\n    path("order/<uuid:order_id>/pay-now/", views_customer.pay_now, name="pay_now"),\n    path("azampay/callback/", views_customer.azampay_callback, name="azampay_callback"),'
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] URLs za pay_now na callback zimeongezwa")
else:
    print("[SKIP] URLs tayari zipo")
