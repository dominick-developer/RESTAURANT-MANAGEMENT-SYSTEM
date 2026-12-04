from pathlib import Path
p = Path("core/customer_app_urls.py")
c = p.read_text(encoding="utf-8")

if "reorder" not in c:
    old = '    path("order/<uuid:order_id>/success/", app.order_success, name="order_success"),'
    new = old + '\n    path("order/<uuid:order_id>/reorder/", app.reorder, name="reorder"),'
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] reorder URL added")
else:
    print("[SKIP] already exists")
