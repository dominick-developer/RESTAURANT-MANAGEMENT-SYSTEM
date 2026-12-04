from pathlib import Path

# 1. Public URLs (kwenye core/urls.py)
p = Path("core/urls.py")
c = p.read_text(encoding="utf-8")

if "rate_order" in c:
    print("[SKIP] Credibility URLs already in core/urls.py")
else:
    # Import
    if "from . import views_credibility" not in c:
        c = c.replace(
            "from . import views",
            "from . import views, views_credibility",
            1,
        )

    # Add URLs (kwenye mwisho wa urlpatterns)
    old_end = "]"
    new_urls = '''    # ═══ Credibility & Rewards ═══
    path("rate/<uuid:order_id>/", views_credibility.rate_order, name="rate_order"),
    path("r/<uuid:restaurant_id>/credibility/", views_credibility.restaurant_credibility, name="restaurant_credibility"),
    path("r/<uuid:restaurant_id>/leaderboard/", views_credibility.staff_leaderboard, name="staff_leaderboard"),
    path("r/<uuid:restaurant_id>/rewards/", views_credibility.reward_distribution, name="reward_distribution"),
]'''
    idx = c.rfind("]")
    c = c[:idx] + new_urls + c[idx+1:]
    p.write_text(c, encoding="utf-8")
    print("[OK] Credibility URLs added to core/urls.py")
