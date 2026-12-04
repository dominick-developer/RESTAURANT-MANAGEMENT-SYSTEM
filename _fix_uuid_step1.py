from pathlib import Path
import re

p = Path("core/models.py")
c = p.read_text(encoding="utf-8")

# Ongeza id field kwa CustomerAccount
old = 'class CustomerAccount(AbstractBaseUser):\n    """Global customer account (across all restaurants)."""\n    username = models.CharField'
new = 'class CustomerAccount(AbstractBaseUser):\n    """Global customer account (across all restaurants)."""\n    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)\n    username = models.CharField'

if old in c:
    c = c.replace(old, new, 1)
    p.write_text(c, encoding="utf-8")
    print("[OK] CustomerAccount.id → UUID")
else:
    print("[WARN] Pattern not matched — angalia models.py")
