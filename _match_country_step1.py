from pathlib import Path

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

if "team_home_country" in c:
    print("[SKIP] Country fields already exist")
    raise SystemExit(0)

# Ongeza country codes kwenye MatchEvent
old = '''    team_home = models.CharField(max_length=80)
    team_away = models.CharField(max_length=80)
    team_home_logo = models.ImageField(upload_to="matches/teams/", blank=True, null=True)
    team_away_logo = models.ImageField(upload_to="matches/teams/", blank=True, null=True)'''

new = '''    team_home = models.CharField(max_length=80)
    team_away = models.CharField(max_length=80)
    team_home_country = models.CharField(max_length=2, blank=True, help_text="ISO country code (mfano: TZ, KE, GB)")
    team_away_country = models.CharField(max_length=2, blank=True, help_text="ISO country code (mfano: TZ, KE, GB)")
    team_home_logo = models.ImageField(upload_to="matches/teams/", blank=True, null=True)
    team_away_logo = models.ImageField(upload_to="matches/teams/", blank=True, null=True)'''

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] team_home_country + team_away_country added to MatchEvent")
else:
    print("[WARN] Pattern not matched")
