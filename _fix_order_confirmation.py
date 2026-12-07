from pathlib import Path

p = Path("templates/core/order_confirmation.html")
if not p.exists():
    print("[SKIP] order_confirmation.html haipo")
    raise SystemExit(0)

c = p.read_text(encoding="utf-8")
orig = c

# Tafuta link ya order_track
if '{% url \'order_track\' session_token=order.session.id %}' in c:
    # Ongeza guard
    old = '{% if customer_session %}\n        <a href="{% url \'order_track\' session_token=order.session.id %}"'
    new = '{% if order.session %}\n        <a href="{% url \'order_track\' session_token=order.session.id %}"'
    
    if old in c:
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] order_confirmation.html: guard added")
    elif 'session_token=order.session.id' in c and '{% if order.session %}' not in c:
        # Simple: replace "customer_session" guard na "order.session"
        c = c.replace('{% if customer_session %}', '{% if order.session %}')
        p.write_text(c, encoding="utf-8")
        print("[OK] order_confirmation.html: replaced customer_session guard")
    else:
        print("[SKIP] Guard already exists or not needed")
else:
    print("[SKIP] order_track link haipo kwenye order_confirmation.html")
