from pathlib import Path
p = Path("templates/core/signup/choice.html")
c = p.read_text(encoding="utf-8")

# Badilisha link ya "Mteja" kuwa /app/onboarding/ moja kwa moja
old = '<a href="{% url \'signup_customer\' %}" class="option-card'
new = '<a href="{% url \'customer_app:app_home\' %}" class="option-card'

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] 'Mteja' card → /app/onboarding/")
else:
    print("[SKIP] Already pointing to app_home or pattern not found")
