from pathlib import Path

# Ongeza kwenye core/urls.py
p = Path("core/urls.py")
c = p.read_text(encoding="utf-8")

if "match_day" in c:
    print("[SKIP] Match day URLs already exist")
    raise SystemExit(0)

# Import
if "from . import views_match_day" not in c:
    c = c.replace(
        "from . import views,",
        "from . import views, views_match_day,",
        1,
    )
    if "from . import views, views_match_day," not in c:
        # Fallback: ongeza import mwisho wa imports
        c = c.replace(
            "from . import landing_views",
            "from . import landing_views, views_match_day",
            1,
        )

# Ongeza URLs kabla ya `]` ya mwisho
new_urls = '''    
    # ═══ Match Day Mode ═══
    path("matches/", views_match_day.matches_list, name="matches_list"),
    path("matches/<uuid:match_id>/", views_match_day.match_detail, name="match_detail"),
    path("matches/<uuid:match_id>/reserve/", views_match_day.make_reservation, name="make_reservation"),
    path("reservation/<uuid:reservation_id>/success/", views_match_day.reservation_success, name="reservation_success"),
    path("api/matches/<uuid:match_id>/countdown/", views_match_day.match_countdown_api, name="match_countdown_api"),
    path("manage/matches/", views_match_day.owner_matches, name="owner_matches"),
    path("manage/matches/<uuid:match_id>/reservations/", views_match_day.owner_reservations, name="owner_reservations"),
]'''

idx = c.rfind("]")
c = c[:idx] + new_urls + c[idx+1:]
p.write_text(c, encoding="utf-8")
print("[OK] Match Day URLs added")
