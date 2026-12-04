from pathlib import Path

p = Path("core/customer_app_urls.py")
c = p.read_text(encoding="utf-8")

adds = [
    ('name="order_now"',       '    path("order-now/", app.order_now_start, name="order_now"),', 'name="dashboard"'),
    ('name="queue_pick"',      '    path("order-now/queue/", app.queue_pick_restaurant, name="queue_pick"),', 'name="order_now"'),
    ('name="queue_join"',      '    path("order-now/queue/join/<uuid:restaurant_id>/", app.queue_join, name="queue_join"),', 'name="queue_pick"'),
    ('name="queue_status"',    '    path("order-now/queue/status/<uuid:ticket_id>/", app.queue_status, name="queue_status"),', 'name="queue_join"'),
    ('name="queue_cancel"',    '    path("order-now/queue/cancel/<uuid:ticket_id>/", app.queue_cancel, name="queue_cancel"),', 'name="queue_status"'),
    ('name="delivery_setup"',  '    path("order-now/delivery/", app.delivery_setup, name="delivery_setup"),', 'name="queue_cancel"'),
    ('name="delivery_confirm"','    path("order-now/delivery/confirm/", app.delivery_confirm, name="delivery_confirm"),', 'name="delivery_setup"'),
]

for marker, new_line, anchor in adds:
    if marker in c:
        print(f"[SKIP] {marker} tayari ipo")
        continue
    # Insert before dashboard path
    if anchor == 'name="dashboard"':
        old = '    path("dashboard/", app.dashboard, name="dashboard"),'
        if old in c:
            c = c.replace(old, new_line + "\n" + old, 1)
            print(f"[OK] {marker} imeongezwa")
        continue
    # Otherwise insert after previous marker line
    if anchor in c:
        # Find the line containing anchor
        lines = c.split("\n")
        for i, line in enumerate(lines):
            if anchor in line:
                lines.insert(i + 1, new_line)
                break
        c = "\n".join(lines)
        print(f"[OK] {marker} imeongezwa")

p.write_text(c, encoding="utf-8")
print("[OK] customer_app_urls.py imehifadhiwa")
