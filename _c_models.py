from pathlib import Path
from datetime import datetime

ts = datetime.now().strftime("%Y%m%d_%H%M%S")
p = Path("core/models.py")
b = p.with_suffix(f".bak_{ts}.py")
b.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
print(f"[OK] Backup: {b.name}")

c = p.read_text(encoding="utf-8")

if "saved_address" in c:
    print("[SKIP] saved_address tayari ipo")
else:
    old = '''    daily_budget = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Bajeti ya kila siku (TZS)")
    language = models.CharField('''
    new = '''    daily_budget = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Bajeti ya kila siku (TZS)")
    saved_address = models.TextField(blank=True, default="", help_text="Anwani ya nyumbani (mfano: Tanzania, Arusha, Ngarenaro, Kituo cha Polisi)")
    saved_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    saved_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    language = models.CharField('''
    if old in c:
        c = c.replace(old, new, 1)
        p.write_text(c, encoding="utf-8")
        print("[OK] CustomerPreference: saved_address, saved_latitude, saved_longitude zimeongezwa")
    else:
        print("[WARN] Pattern haipo — angalia manually")
