from pathlib import Path

p = Path("templates/core/customer_app/dashboard.html")
c = p.read_text(encoding="utf-8")

if "credibility_map" in c:
    print("[SKIP] Credibility badge already in dashboard")
    raise SystemExit(0)

# Tafuta card ya restaurant na ongeza badge
old_card = '''<div class="flex-1 min-w-0">
                            <p class="font-bold text-gray-900 truncate">{{ r.name }}</p>
                            <p class="text-xs text-gray-500 truncate">{{ r.region }} • {{ r.get_category_display }}</p>
                            <p class="distance-badge text-xs font-bold text-orange-600 mt-0.5 hidden"></p>
                        </div>'''

new_card = '''<div class="flex-1 min-w-0">
                            <div class="flex items-center gap-2">
                                <p class="font-bold text-gray-900 truncate">{{ r.name }}</p>
                                {% with cred=credibility_map|get_item:r.id %}
                                {% if cred and cred.total_reviews >= 3 %}
                                <span class="flex-shrink-0 bg-yellow-100 text-yellow-800 text-[10px] font-black px-1.5 py-0.5 rounded-full">
                                    ⭐ {{ cred.overall_score }}
                                </span>
                                {% endif %}
                                {% endwith %}
                            </div>
                            <p class="text-xs text-gray-500 truncate">{{ r.region }} • {{ r.get_category_display }}</p>
                            <p class="distance-badge text-xs font-bold text-orange-600 mt-0.5 hidden"></p>
                        </div>'''

if old_card in c:
    c = c.replace(old_card, new_card, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] Credibility badge added to restaurant cards")
else:
    print("[WARN] Restaurant card block not matched — ongeza manually")
